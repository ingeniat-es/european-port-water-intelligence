#!/usr/bin/env python3
"""
T-005 — build the per-port retrieval manifest.

Combines:
  * the MODELLED rows written by t005_retrieve_cmemes.py (Copernicus Marine)
  * the OBSERVED rows written by t005_retrieve_emodnet.py (EMODnet platform files)

into one CSV with the columns required by the task brief:
    port, product, variables, time range, bytes, grid point, distance, status

Observed and modelled rows are kept in SEPARATE rows and flagged with the
`channel` column (`modelled` / `observed`). They are never merged into a single
value or a single file (data-quality rules 4 and 7: a model grid point near a
port is never an in-port measurement).

The platform -> port mapping comes from the T-002 probe (the nearest in-situ
platform per parameter within 50 km of the port).

Usage:
    /tmp/cmvenv/bin/python projects/european_port_atlas/scripts/t005_build_manifest.py \
        --modelled projects/european_port_atlas/data/reference/t005_retrieval_manifest.csv \
        --provenance projects/european_port_atlas/data/reference/t005_emodnet_provenance.csv \
        --probe projects/european_port_atlas/data/raw/t002/emodnet_platform_probe.csv \
        --port-csv projects/european_port_atlas/data/reference/port_coordinates.csv \
        --out projects/european_port_atlas/data/reference/t005_retrieval_manifest.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import os
from collections import defaultdict
from datetime import datetime, timezone

FIELDS = [
    "port_id", "port_name", "country", "latitude", "longitude",
    "channel", "product_id", "dataset_id", "variables", "parameter_role",
    "time_start", "time_end", "n_time_steps", "bytes", "file",
    "grid_point_lat", "grid_point_lon", "distance_from_port_km",
    "box_half_deg", "depth_m", "status", "notes", "retrieval_date",
]


def platform_port_map(probe_csv: str) -> dict[str, list[str]]:
    """platform code -> sorted list of ports that selected it (T-002 nearest platform)."""
    m: dict[str, set[str]] = defaultdict(set)
    with open(probe_csv, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            for key in ("temp_platform", "sal_platform", "turb_platform", "dox_platform"):
                code = (r.get(key) or "").strip()
                if code:
                    m[code].add(r["port_id"])
    return {k: sorted(v) for k, v in m.items()}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelled", required=True,
                    help="modelled-only manifest written by t005_retrieve_cmemes.py")
    ap.add_argument("--provenance", required=True)
    ap.add_argument("--probe", required=True)
    ap.add_argument("--port-csv", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--summary-json", default="")
    args = ap.parse_args()

    with open(args.port_csv, newline="", encoding="utf-8") as fh:
        ports = {r["port_id"]: r for r in csv.DictReader(fh)}
    plat_ports = platform_port_map(args.probe)

    rows: list[dict] = []

    # ---- modelled rows -------------------------------------------------------
    # Only rows whose channel is 'modelled' are taken, so this script is safe to
    # re-run even if it is pointed at an already-combined manifest.
    if os.path.exists(args.modelled):
        with open(args.modelled, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                if r.get("channel") not in ("", "modelled"):
                    continue
                r["channel"] = "modelled"
                rows.append({k: r.get(k, "") for k in FIELDS})

    # ---- observed rows -------------------------------------------------------
    obs_summary: dict[str, dict] = {}
    if os.path.exists(args.provenance):
        with open(args.provenance, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                plat = r.get("platform_id", "")
                for pid in plat_ports.get(plat, []):
                    p = ports.get(pid, {})
                    st = r.get("status", "")
                    if st in ("ok", "already_present"):
                        role = "in-situ measurement"
                    elif st == "no_files_listed":
                        role = "in-situ measurement (no file published)"
                    else:
                        role = "in-situ measurement (retrieval failed)"
                    rows.append({
                        "port_id": pid,
                        "port_name": p.get("port_name", ""),
                        "country": p.get("country", ""),
                        "latitude": p.get("latitude", ""),
                        "longitude": p.get("longitude", ""),
                        "channel": "observed",
                        "product_id": "EMODnet Physics ERDDAP",
                        "dataset_id": f"platform:{plat}",
                        "variables": r.get("parameter", "") or "(see file metadata)",
                        "parameter_role": role,
                        "time_start": "", "time_end": "", "n_time_steps": "",
                        "bytes": r.get("bytes", "0"),
                        "file": (f"projects/european_port_atlas/data/raw/t005/emodnet/"
                                 f"{plat}/{r.get('filename', '')}"),
                        # the observed platform's own coordinates are the measurement
                        # location; the distance from the port is carried per platform
                        "grid_point_lat": "", "grid_point_lon": "",
                        "distance_from_port_km": "",
                        "box_half_deg": "", "depth_m": "",
                        "status": st,
                        "notes": (f"source_url={r.get('source_url', '')}; "
                                  f"sha256={r.get('sha256', '')}; {r.get('notes', '')}").strip(),
                        "retrieval_date": (r.get("retrieved_utc", "") or "")[:10],
                    })

    # platform -> distance from port (from the T-002 probe)
    with open(args.probe, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            for pre in ("temp", "sal", "turb", "dox"):
                code = (r.get(f"{pre}_platform") or "").strip()
                dist = (r.get(f"{pre}_distance_km") or "").strip()
                if not code or not dist:
                    continue
                for row in rows:
                    if row["channel"] == "observed" and row["dataset_id"] == f"platform:{code}" \
                            and row["port_id"] == r["port_id"] and not row["distance_from_port_km"]:
                        row["distance_from_port_km"] = dist

    order = {pid: i for i, pid in enumerate(ports)}
    rows.sort(key=lambda r: (order.get(r["port_id"], 99), r["channel"], r["dataset_id"],
                              r.get("file", "")))

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    # ---- summary -------------------------------------------------------------
    per_port = defaultdict(lambda: {"modelled_ok": 0, "modelled_rows": 0, "observed_ok": 0,
                                    "observed_rows": 0, "bytes": 0, "statuses": []})
    for r in rows:
        d = per_port[r["port_id"]]
        d["bytes"] += int(r.get("bytes") or 0)
        if r["channel"] == "modelled":
            d["modelled_rows"] += 1
            if r["status"] == "ok":
                d["modelled_ok"] += 1
        else:
            d["observed_rows"] += 1
            if r["status"] in ("ok", "already_present"):
                d["observed_ok"] += 1
        d["statuses"].append(r["status"])
    summary = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "manifest": args.out,
        "rows": len(rows),
        "ports": len(per_port),
        "modelled_rows": sum(v["modelled_rows"] for v in per_port.values()),
        "modelled_ok": sum(v["modelled_ok"] for v in per_port.values()),
        "observed_rows": sum(v["observed_rows"] for v in per_port.values()),
        "observed_ok": sum(v["observed_ok"] for v in per_port.values()),
        "total_bytes": sum(v["bytes"] for v in per_port.values()),
        "per_port": {k: {kk: vv for kk, vv in v.items() if kk != "statuses"}
                     for k, v in per_port.items()},
    }
    if args.summary_json:
        with open(args.summary_json, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "per_port"}, indent=1))
    print(f"wrote {args.out} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
