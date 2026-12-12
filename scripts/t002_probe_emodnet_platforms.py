#!/usr/bin/env python3
"""
T-002 survey probe: EMODnet Physics in-situ observation coverage near each candidate port.

Source (approved): EMODnet Physics ERDDAP, dataset `EP_PLATFORMS_METADATA`
("EMODnet Physics - Collection of platforms metadata").
Endpoint pattern:
  https://erddap.emodnet-physics.eu/erddap/tabledap/EP_PLATFORMS_METADATA.csv
      ?<vars>&latitude%3E=<lat0>&latitude%3C=<lat1>&longitude%3E=<lon0>&longitude%3C=<lon1>

The ERDDAP performs server-side range filtering, so only the small subset of
platforms inside the request box is transferred (a few kB per port).

What is recorded per port (evidence for the T-002 verdicts):
  * nearest platform reporting water temperature   (p33_watertemperature=1 / parameter TEMP)
  * nearest platform reporting salinity            (p33_watersalinity=1  / parameter PSAL)
  * nearest platform reporting optical/turbidity   (p33_optical=1        / parameters TUR*, TURB, ...)
  * nearest platform reporting dissolved oxygen    (p33_dissolvedoxygen=1/ parameters DOX1, DOXY, ...)
  * great-circle distance port -> platform (km) and the platform's
    first/last observation dates (record length of the series)

No measurements are downloaded here: only platform metadata rows.

Usage:
    python3 t002_probe_emodnet_platforms.py \
        --port-csv projects/european_port_atlas/data/reference/port_coordinates.csv \
        --out-csv  projects/european_port_atlas/data/raw/t002/emodnet_platform_probe.csv \
        --radius-km 50
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ERDDAP_BASE = "https://erddap.emodnet-physics.eu/erddap/tabledap/EP_PLATFORMS_METADATA.csv"
DATASET_URL = "https://erddap.emodnet-physics.eu/erddap/info/EP_PLATFORMS_METADATA/index.json"
USER_AGENT = "bwms-intelligence-hub-research/0.1 (T-002 dataset survey)"

VARS = [
    "PLATFORMCODE",
    "call_name",
    "latitude",
    "longitude",
    "firstdateobservation",
    "lastdateobservation",
    "p33_watertemperature",
    "p33_watersalinity",
    "p33_optical",
    "p33_dissolvedoxygen",
    "parameters",
]

TURBIDITY_TOKENS = ("TUR", "TURB", "TUR4", "TUR6", "TUR1", "TUR2", "TUR3", "TUR5")
DO_TOKENS = ("DOX", "DOXY", "DOX1", "DOX2")


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def build_url(lat: float, lon: float, radius_km: float) -> str:
    dlat = radius_km / 111.32
    dlon = radius_km / (111.32 * max(math.cos(math.radians(lat)), 0.15))
    # ERDDAP comparison syntax: `variable%3E=value` (operator percent-encoded,
    # `=` literal). A plain `variable=%3E=value` is rejected with HTTP 400
    # "Unrecognized constraint variable".
    q = [
        ("", ",".join(VARS)),
        ("latitude%3E", f"{lat - dlat:.4f}"),
        ("latitude%3C", f"{lat + dlat:.4f}"),
        ("longitude%3E", f"{lon - dlon:.4f}"),
        ("longitude%3C", f"{lon + dlon:.4f}"),
    ]
    parts = []
    for i, (k, v) in enumerate(q):
        enc = urllib.parse.quote(v, safe="=,:+.-")
        # The ERDDAP variable list is the first, unnamed query parameter:
        #   .../EP_PLATFORMS_METADATA.csv?var1,var2&latitude%3E=51.0&...
        parts.append(enc if i == 0 else f"{k}={enc}")
    return ERDDAP_BASE + "?" + "&".join(parts)


def fetch(url: str, timeout: int = 300) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def parse_platforms(text: str) -> list[dict]:
    rows = list(csv.reader(text.splitlines()))
    if not rows:
        return []
    header = rows[0]
    out = []
    for row in rows[1:]:
        if len(row) < len(header):
            continue
        rec = dict(zip(header, row))
        try:
            rec["latitude"] = float(rec["latitude"])
            rec["longitude"] = float(rec["longitude"])
        except (TypeError, ValueError):
            continue
        rec["parameters_list"] = [
            p.strip().upper() for p in (rec.get("parameters") or "").split(",") if p.strip()
        ]
        out.append(rec)
    return out


def has_token(rec: dict, tokens) -> bool:
    return any(p.startswith(tokens) or p in tokens for p in rec["parameters_list"])


def flag(rec: dict, key: str) -> bool:
    return str(rec.get(key, "")).strip() in ("1", "1.0", "True", "true")


def nearest(records: list[dict], plat_lat: float, plat_lon: float, predicate) -> dict | None:
    best = None
    for rec in records:
        if not predicate(rec):
            continue
        d = haversine_km(plat_lat, plat_lon, rec["latitude"], rec["longitude"])
        if best is None or d < best["distance_km"]:
            best = dict(rec)
            best["distance_km"] = round(d, 2)
    return best


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port-csv", required=True)
    ap.add_argument("--out-csv", required=True)
    ap.add_argument("--radius-km", type=float, default=50.0)
    ap.add_argument("--retrieval-date", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    args = ap.parse_args()

    with open(args.port_csv, newline="", encoding="utf-8") as fh:
        ports = list(csv.DictReader(fh))

    fieldnames = [
        "port_id", "port_name", "country", "latitude", "longitude",
        "probe_radius_km", "platforms_in_radius",
        "temp_platform", "temp_distance_km", "temp_first_obs", "temp_last_obs", "temp_params",
        "sal_platform", "sal_distance_km", "sal_first_obs", "sal_last_obs", "sal_params",
        "turb_platform", "turb_distance_km", "turb_first_obs", "turb_last_obs", "turb_params",
        "dox_platform", "dox_distance_km", "dox_first_obs", "dox_last_obs", "dox_params",
        "status", "retrieval_date", "endpoint",
    ]
    rows = []
    for p in ports:
        lat, lon = float(p["latitude"]), float(p["longitude"])
        url = build_url(lat, lon, args.radius_km)
        row = {k: "" for k in fieldnames}
        row.update(
            port_id=p["port_id"], port_name=p["port_name"], country=p["country"],
            latitude=p["latitude"], longitude=p["longitude"],
            probe_radius_km=args.radius_km, retrieval_date=args.retrieval_date,
            endpoint=url,
        )
        try:
            recs = parse_platforms(fetch(url))
            row["platforms_in_radius"] = len(recs)
            t = nearest(recs, lat, lon, lambda r: flag(r, "p33_watertemperature") or has_token(r, ("TEMP",)))
            s = nearest(recs, lat, lon, lambda r: flag(r, "p33_watersalinity") or has_token(r, ("PSAL",)))
            tb = nearest(recs, lat, lon, lambda r: flag(r, "p33_optical") or has_token(r, TURBIDITY_TOKENS))
            do = nearest(recs, lat, lon, lambda r: flag(r, "p33_dissolvedoxygen") or has_token(r, DO_TOKENS))
            for key, hit in (("temp", t), ("sal", s), ("turb", tb), ("dox", do)):
                if hit:
                    row[f"{key}_platform"] = hit.get("PLATFORMCODE") or hit.get("call_name")
                    row[f"{key}_distance_km"] = hit["distance_km"]
                    row[f"{key}_first_obs"] = hit.get("firstdateobservation", "")
                    row[f"{key}_last_obs"] = hit.get("lastdateobservation", "")
                    row[f"{key}_params"] = ";".join(hit["parameters_list"])[:300]
            row["status"] = "ok"
        except urllib.error.HTTPError as exc:
            row["status"] = f"http_error:{exc.code}"
        except Exception as exc:  # pragma: no cover
            row["status"] = f"error:{type(exc).__name__}:{exc}"[:160]
        rows.append(row)
        print(f"{p['port_id']:>12} {p['port_name']:<14} {row['status']:<12} "
              f"platforms={row['platforms_in_radius']:<4} "
              f"T={row['temp_distance_km']} S={row['sal_distance_km']} "
              f"Tu={row['turb_distance_km']} DO={row['dox_distance_km']}", flush=True)
        time.sleep(0.5)

    import os
    os.makedirs(os.path.dirname(os.path.abspath(args.out_csv)), exist_ok=True)
    with open(args.out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {args.out_csv} ({len(rows)} ports)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
