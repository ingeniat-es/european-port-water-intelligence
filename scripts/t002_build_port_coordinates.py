#!/usr/bin/env python3
"""
T-002 step 4: build `projects/european_port_atlas/data/reference/port_coordinates.csv`.

Coordinate provenance
---------------------
Primary source : Wikidata Query Service (https://query.wikidata.org/sparql),
                 property P625 (coordinate location) on the port entity.
Cross-check    : English Wikipedia MediaWiki API `prop=coordinates`
                 (https://en.wikipedia.org/w/api.php) - infobox coordinate for
                 the same article title. Used only as an independent
                 corroboration of the Wikidata point; when the two agree
                 within 5 km the article title is recorded in the `source`
                 column as a secondary reference.

Both services are open, anonymous, read-only and require no registration.
They are *reference/metadata* sources for port locations only - no
environmental measurements are taken from them.

No values are hand-edited: every row is produced by the two live API calls
below, and the raw API responses are stored next to the output so the file
can be regenerated and audited.

Usage:
    python3 t002_build_port_coordinates.py \
        --out-csv projects/european_port_atlas/data/reference/port_coordinates.csv \
        --raw-dir projects/european_port_atlas/data/raw/t002/port_coordinates
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

WDQS = "https://query.wikidata.org/sparql"
WPAPI = "https://en.wikipedia.org/w/api.php"
UA = "bwms-intelligence-hub-research/0.1 (T-002 port coordinate reference)"

# port_id -> (port_name, country, wikidata QID, English Wikipedia article title)
PORTS = [
    ("NL-ROT", "Rotterdam", "Netherlands", "Q1027807", "Port of Rotterdam"),
    ("BE-ANR", "Antwerp", "Belgium", "Q662529", "Port of Antwerp"),
    ("DE-HAM", "Hamburg", "Germany", "Q3964", "Port of Hamburg"),
    ("DE-BRE", "Bremen", "Germany", "Q850424", "Ports of Bremen"),
    ("FR-LHV", "Le Havre", "France", "Q1129891", "Port of Le Havre"),
    ("FR-MRS", "Marseille", "France", "Q1902682", "Port of Marseille-Fos"),
    ("ES-BCN", "Barcelona", "Spain", "Q1349796", "Port of Barcelona"),
    ("ES-VLC", "Valencia", "Spain", "Q2069059", "Port of Valencia"),
    ("ES-BIL", "Bilbao", "Spain", "Q2156122", "Port of Bilbao"),
    ("ES-ALG", "Algeciras", "Spain", "Q2516978", "Port of Algeciras"),
    ("ES-TAR", "Tarragona", "Spain", "Q3324718", "Port of Tarragona"),
    ("IT-GEN", "Genoa", "Italy", "Q1515803", "Port of Genoa"),
    ("IT-TRS", "Trieste", "Italy", "Q1567848", "Port of Trieste"),
    ("IT-VCE", "Venice", "Italy", "Q610148", "Port of Venice"),
    ("GR-PIR", "Piraeus", "Greece", "Q82310", "Port of Piraeus"),
    ("GR-SKG", "Thessaloniki", "Greece", "Q7231282", "Port of Thessaloniki"),
    ("TR-IST", "Istanbul", "Turkey", "Q7231163", "Port of Istanbul"),
    ("RO-CTN", "Constanta", "Romania", "Q822981", "Port of Constanța"),
    ("PL-GDN", "Gdansk", "Poland", "Q1567868", "Port of Gdańsk"),
    ("PL-GDY", "Gdynia", "Poland", "Q4352784", "Port of Gdynia"),
    ("FI-HEL", "Helsinki", "Finland", "Q4357584", "Port of Helsinki"),
    ("SE-STO", "Stockholm", "Sweden", "Q34966404", "Port of Stockholm"),
    ("SE-GOT", "Gothenburg", "Sweden", "Q1796227", "Port of Gothenburg"),
    ("NO-OSL", "Oslo", "Norway", "Q1542098", "Oslo Port Authority"),
    ("DK-CPH", "Copenhagen", "Denmark", "Q1252907", "Port of Copenhagen"),
    ("PT-LIS", "Lisbon", "Portugal", "Q3398511", "Port of Lisbon"),
    ("PT-SIN", "Sines", "Portugal", "Q7231266", "Port of Sines"),
    ("IE-DUB", "Dublin", "Ireland", "Q2182478", "Dublin Port"),
    ("IE-CORK", "Cork", "Ireland", "Q7231122", "Port of Cork"),
    ("GB-SOU", "Southampton", "United Kingdom", "Q7231265", "Port of Southampton"),
]

# Preferred port-type vocabulary, derived from Wikidata P31 (instance of).
# Ordered from most specific to least specific.
TYPE_PRIORITY = ["deep water port", "container terminal", "passenger ship terminal",
                 "seaport", "port", "infrastructure", "port authority", "organization"]


def haversine_km(lat1, lon1, lat2, lon2) -> float:
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def http_json(url: str, timeout: int = 120, retries: int = 4):
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA,
                                                       "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8", "replace"))
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(5 * (attempt + 1))
    raise last


def wd_query(qids: list[str]) -> dict:
    values = " ".join(f"wd:{q}" for q in qids)
    query = f"""
SELECT ?item ?itemLabel ?coord ?typeLabel ?countryLabel WHERE {{
  VALUES ?item {{ {values} }}
  ?item wdt:P625 ?coord .
  OPTIONAL {{ ?item wdt:P31 ?type . }}
  OPTIONAL {{ ?item wdt:P17 ?country . }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}"""
    url = WDQS + "?" + urllib.parse.urlencode({"query": query, "format": "json"})
    return http_json(url)


def wd_entity(qid: str) -> dict:
    url = f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json"
    return http_json(url)


def wp_coords(title: str):
    url = WPAPI + "?" + urllib.parse.urlencode({
        "action": "query", "titles": title, "prop": "coordinates",
        "redirects": 1, "format": "json"})
    data = http_json(url)
    out = {}
    for _, page in data["query"]["pages"].items():
        c = page.get("coordinates")
        if c:
            out = {"title": page.get("title"), "lat": c[0]["lat"], "lon": c[0]["lon"]}
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-csv", required=True)
    ap.add_argument("--raw-dir", required=True)
    ap.add_argument("--retrieval-date", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    ap.add_argument("--reuse-raw", action="store_true",
                    help="reuse cached raw API responses in --raw-dir instead of re-querying "
                         "(WDQS applies aggressive rate limits; caching keeps the build reproducible "
                         "without hammering the endpoint)")
    args = ap.parse_args()
    os.makedirs(args.raw_dir, exist_ok=True)

    qids = [p[3] for p in PORTS]
    wd_path = os.path.join(args.raw_dir, "wikidata_sparql_raw.json")
    if args.reuse_raw and os.path.exists(wd_path):
        with open(wd_path, encoding="utf-8") as fh:
            wd_raw = json.load(fh)
        print("reusing cached", wd_path)
    else:
        wd_raw = wd_query(qids)
        with open(wd_path, "w", encoding="utf-8") as fh:
            json.dump(wd_raw, fh, indent=1)

    by_qid: dict[str, dict] = {}
    for b in wd_raw["results"]["bindings"]:
        qid = b["item"]["value"].rsplit("/", 1)[-1]
        rec = by_qid.setdefault(qid, {"coords": set(), "types": set(), "countries": set(),
                                      "label": b["itemLabel"]["value"]})
        raw = b["coord"]["value"]
        # SPARQL WKT is "Point(<lon> <lat>)" - longitude first.
        lon_s, lat_s = raw.replace("Point(", "").replace(")", "").split()
        rec["coords"].add((round(float(lon_s), 6), round(float(lat_s), 6)))
        if "typeLabel" in b:
            rec["types"].add(b["typeLabel"]["value"])
        if "countryLabel" in b:
            rec["countries"].add(b["countryLabel"]["value"])

    # Prefer the coordinate that the English Wikipedia infobox corroborates.
    rows = []
    wp_path = os.path.join(args.raw_dir, "wikipedia_infobox_coords_raw.json")
    if args.reuse_raw and os.path.exists(wp_path):
        with open(wp_path, encoding="utf-8") as fh:
            wp_raw = json.load(fh)
    else:
        wp_raw = {}
    for pid, name, country, qid, article in PORTS:
        rec = by_qid[qid]
        try:
            if args.reuse_raw and pid in wp_raw:
                wp = wp_raw[pid]
            else:
                wp = wp_coords(article)
        except Exception as exc:  # noqa: BLE001
            wp = {"error": str(exc)}
        wp_raw[pid] = wp
        coords = sorted(rec["coords"])
        chosen, wp_note = None, ""
        if "lat" in wp:
            wp_pt = (round(float(wp["lon"]), 6), round(float(wp["lat"]), 6))
            ranked = sorted(coords, key=lambda c: haversine_km(wp_pt[1], wp_pt[0], c[1], c[0]))
            chosen = ranked[0]
            d = haversine_km(chosen[1], chosen[0], wp_pt[1], wp_pt[0])
            wp_note = (f"; corroborated by en.wikipedia '{wp['title']}' infobox "
                       f"({wp['lat']}, {wp['lon']}), delta {d:.2f} km")
            if d > 5.0:
                wp_note += " [WARNING: >5 km from infobox point]"
        else:
            chosen = coords[0]
            wp_note = "; en.wikipedia infobox coordinate unavailable"

        types = sorted(rec["types"])
        ptype = next((t for t in TYPE_PRIORITY if t in types), types[0] if types else "")
        source = (f"Wikidata {qid} P625 coordinate location ({rec['label']}); "
                  f"retrieved {args.retrieval_date}{wp_note}")
        rows.append({
            "port_id": pid,
            "port_name": name,
            "country": country,
            "latitude": f"{chosen[1]:.6f}",
            "longitude": f"{chosen[0]:.6f}",
            "port_type": ptype,
            "source": source,
        })
        print(f"{pid:8s} {name:14s} {chosen[1]:.6f},{chosen[0]:.6f}  type={ptype}")
        time.sleep(3)

    with open(wp_path, "w", encoding="utf-8") as fh:
        json.dump(wp_raw, fh, indent=1)

    fields = ["port_id", "port_name", "country", "latitude", "longitude", "port_type", "source"]
    os.makedirs(os.path.dirname(os.path.abspath(args.out_csv)), exist_ok=True)
    with open(args.out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {args.out_csv} ({len(rows)} ports)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
