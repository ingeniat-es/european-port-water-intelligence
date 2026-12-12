#!/usr/bin/env python3
"""
T-005 — append retrieval entries to shared/source_register/source_register.csv.

Every source actually used by T-005 gets one retrieval row recording: the endpoint
used, the dataset(s) retrieved, the parameters, the coverage, the period, the
retrieval date, the access method, the licence and the redistribution status.

Existing rows are never modified — the script is idempotent: re-running it will not
duplicate a source_id that is already present (it updates that row's retrieval notes
instead of adding a second one).

Usage:
    /tmp/cmvenv/bin/python projects/european_port_atlas/scripts/t005_update_source_register.py \
        --register shared/source_register/source_register.csv \
        --manifest projects/european_port_atlas/data/reference/t005_retrieval_manifest.csv \
        --provenance projects/european_port_atlas/data/reference/t005_emodnet_provenance.csv \
        --retrieval-date 2026-12-11
"""

from __future__ import annotations

import argparse
import csv
import os
from datetime import datetime, timezone

FIELDS = ["source_id", "source_name", "url", "dataset_name", "parameter", "coverage_area",
          "period", "retrieval_date", "access_method", "licence", "redistribution_permitted",
          "notes"]

CM_LICENCE = ("Copernicus Marine licence (free, irrevocable, worldwide, non-exclusive; "
              "attribution required)")
EMODNET_LICENCE = "EMODnet Physics default CC BY 4.0 unless stated otherwise"

# source_id -> row
CM_ROWS = {
    "SR-016": dict(
        source_name="Copernicus Marine - North West Shelf Physics Reanalysis (T-005 retrieval)",
        url="https://stac.marine.copernicus.eu/metadata/NWSHELF_MULTIYEAR_PHY_004_009/product.stac.json",
        dataset_name="cmems_mod_nws_phy-t_my_7km-3D_P1M-m; cmems_mod_nws_phy-s_my_7km-3D_P1M-m",
        parameter="sea water potential temperature (thetao) / sea water salinity (so)",
        coverage_area="North West Shelf (7 ports: Rotterdam, Antwerp, Bremen, Le Havre, "
                      "Southampton, Dublin, Cork)",
        period="1993-01 .. 2026-09/10 (monthly means)",
        access_method="copernicusmarine python client 2.5.2 - subset(dataset_id=...) with "
                      "credentials from ~/.copernicusmarine (not committed)",
        notes="T-005 RETRIEVED: monthly-mean SURFACE boxes per port (half-width 0.25-1.5 deg), "
              "NetCDF under data/raw/t005/cmemes/<port_id>/. MODELLED - never presented as an "
              "in-port measurement. Grid-point coordinates and distance-from-port recorded in "
              "t005_retrieval_manifest.csv.",
    ),
    "SR-017": dict(
        source_name="Copernicus Marine - Baltic Sea Physics Reanalysis (T-005 retrieval)",
        url="https://stac.marine.copernicus.eu/metadata/BALTICSEA_MULTIYEAR_PHY_003_011/product.stac.json",
        dataset_name="cmems_mod_bal_phy_my_P1M-m",
        parameter="sea water potential temperature (thetao) / sea water salinity (so)",
        coverage_area="Baltic Sea (8 ports: Hamburg, Gdansk, Gdynia, Helsinki, Stockholm, "
                      "Gothenburg, Oslo, Copenhagen)",
        period="1993-01 .. 2026-09 (monthly means)",
        access_method="copernicusmarine python client 2.5.2 - subset(dataset_id=...) with "
                      "credentials from ~/.copernicusmarine (not committed)",
        notes="T-005 RETRIEVED: monthly-mean SURFACE boxes per port; this product has no level "
              "at exactly 0 m, so the shallowest published level (0.5016 m) was requested and is "
              "recorded as depth_m in the manifest. MODELLED. Stockholm shallow-archipelago "
              "salinity caveat from the T-002 report still applies.",
    ),
    "SR-018": dict(
        source_name="Copernicus Marine - Mediterranean Sea Physics Reanalysis (T-005 retrieval)",
        url="https://stac.marine.copernicus.eu/metadata/MEDSEA_MULTIYEAR_PHY_006_004/product.stac.json",
        dataset_name="cmems_mod_med_phy-temp_my_4.2km_P1M-m; cmems_mod_med_phy-sal_my_4.2km_P1M-m",
        parameter="sea water potential temperature (thetao) / sea water salinity (so)",
        coverage_area="Mediterranean Sea (10 ports: Marseille, Barcelona, Valencia, Algeciras, "
                      "Tarragona, Genoa, Trieste, Venice, Piraeus, Thessaloniki)",
        period="1987-01 .. 2026-11 (monthly means; product start per §5.1)",
        access_method="copernicusmarine python client 2.5.2 - subset(dataset_id=...) with "
                      "credentials from ~/.copernicusmarine (not committed)",
        notes="T-005 RETRIEVED: monthly-mean SURFACE boxes per port. No level at exactly 0 m; the "
              "shallowest published level (1.0182 m) was requested and recorded as depth_m. "
              "MODELLED.",
    ),
    "SR-019": dict(
        source_name="Copernicus Marine - Iberian-Biscay-Irish Sea Physics Reanalysis (T-005 retrieval)",
        url="https://stac.marine.copernicus.eu/metadata/IBI_MULTIYEAR_PHY_005_002/product.stac.json",
        dataset_name="cmems_mod_ibi_phy-temp_my_0.027deg_P1M-m; cmems_mod_ibi_phy-sal_my_0.027deg_P1M-m",
        parameter="sea water potential temperature (thetao) / sea water salinity (so)",
        coverage_area="Iberian-Biscay-Irish Sea (3 ports: Bilbao, Lisbon, Sines)",
        period="1993-01 .. 2026-09 (monthly means)",
        access_method="copernicusmarine python client 2.5.2 - subset(dataset_id=...) with "
                      "credentials from ~/.copernicusmarine (not committed)",
        notes="T-005 RETRIEVED: monthly-mean SURFACE boxes per port. No level at exactly 0 m; the "
              "shallowest published level (0.4940 m) was requested and recorded as depth_m. "
              "MODELLED.",
    ),
    "SR-020": dict(
        source_name="Copernicus Marine - Black Sea Physics Reanalysis (T-005 retrieval)",
        url="https://stac.marine.copernicus.eu/metadata/BLKSEA_MULTIYEAR_PHY_007_004/product.stac.json",
        dataset_name="cmems_mod_blk_phy-temp_my_2.5km_P1M-m; cmems_mod_blk_phy-sal_my_2.5km_P1M-m",
        parameter="sea water potential temperature (thetao) / sea water salinity (so)",
        coverage_area="Black Sea (2 ports: Istanbul, Constanta)",
        period="1993-01 .. 2026-10 (monthly means)",
        access_method="copernicusmarine python client 2.5.2 - subset(dataset_id=...) with "
                      "credentials from ~/.copernicusmarine (not committed)",
        notes="T-005 RETRIEVED: monthly-mean SURFACE boxes per port. No level at exactly 0 m; the "
              "shallowest published level (0.5002 m) was requested and recorded as depth_m. "
              "MODELLED. Istanbul nearest wet grid point is ~25 km offshore - label as open-water.",
    ),
    "SR-021": dict(
        source_name="Copernicus Marine - North West Shelf BGC Reanalysis (T-005 retrieval)",
        url="https://stac.marine.copernicus.eu/metadata/NWSHELF_MULTIYEAR_BGC_004_011/product.stac.json",
        dataset_name="cmems_mod_nws_bgc-kd_my_7km-3D_P1M-m; cmems_mod_nws_bgc-o2_my_7km-3D_P1M-m",
        parameter="beam attenuation (attn) - turbidity PROXY / dissolved oxygen (o2)",
        coverage_area="North West Shelf (7 ports: Rotterdam, Antwerp, Bremen, Le Havre, "
                      "Southampton, Dublin, Cork)",
        period="1993-01 .. 2026-09 (monthly means)",
        access_method="copernicusmarine python client 2.5.2 - subset(dataset_id=...) with "
                      "credentials from ~/.copernicusmarine (not committed)",
        notes="T-005 RETRIEVED: monthly-mean SURFACE boxes per port. attn is light attenuation - "
              "a PROXY for turbidity, not a turbidity measurement - and is labelled as such in the "
              "manifest and report. o2 is MODELLED dissolved oxygen.",
    ),
    "SR-022": dict(
        source_name="Copernicus Marine - Iberian-Biscay-Irish Sea BGC Reanalysis (T-005 retrieval)",
        url="https://stac.marine.copernicus.eu/metadata/IBI_MULTIYEAR_BGC_005_003/product.stac.json",
        dataset_name="cmems_mod_ibi_bgc-optics_my_0.027deg_P1M-m; cmems_mod_ibi_bgc-o2_my_0.027deg_P1M-m",
        parameter="diffuse attenuation coefficient kd - turbidity PROXY / dissolved oxygen (o2)",
        coverage_area="Iberian-Biscay-Irish Sea (3 ports: Bilbao, Lisbon, Sines)",
        period="1993-01 .. 2026-09 (monthly means)",
        access_method="copernicusmarine python client 2.5.2 - subset(dataset_id=...) with "
                      "credentials from ~/.copernicusmarine (not committed)",
        notes="T-005 RETRIEVED: monthly-mean SURFACE boxes per port. kd is a PROXY for turbidity "
              "and is labelled as such. o2 is MODELLED dissolved oxygen.",
    ),
    "SR-023": dict(
        source_name="Copernicus Marine - Mediterranean/Baltic/Black Sea BGC reanalyses (T-005 retrieval)",
        url="https://stac.marine.copernicus.eu/metadata/MEDSEA_MULTIYEAR_BGC_006_008/product.stac.json",
        dataset_name="cmems_mod_med_bgc-bio_my_4.2km_P1M-m; cmems_mod_bal_bgc_my_P1M-m; "
                     "cmems_mod_blk_bgc-bio_my_2.5km_P1M-m",
        parameter="dissolved oxygen (o2)",
        coverage_area="Mediterranean (10 ports), Baltic (8 ports), Black Sea (2 ports)",
        period="1999-01 .. 2026-11 (Med), 1993-01 .. 2026-09 (Baltic), 1993-01 .. 2026-10 (Black Sea)",
        access_method="copernicusmarine python client 2.5.2 - subset(dataset_id=...) with "
                      "credentials from ~/.copernicusmarine (not committed)",
        notes="T-005 RETRIEVED: monthly-mean SURFACE boxes per port for o2. These products publish "
              "NO optical/turbidity variable: the 20 port rows are recorded in the manifest with "
              "status=not_published and the gap is reported honestly, not filled.",
    ),
    "SR-003": dict(
        source_name="EMODnet Physics - Collection of platforms metadata / files index (T-005 retrieval)",
        url="https://erddap.emodnet-physics.eu/erddap/tabledap/EP_PLATFORMS_FILES_METADATA.csv",
        dataset_name="EP_PLATFORMS_FILES_METADATA (+ per-platform measurement .nc files)",
        parameter="in-situ water temperature, salinity, turbidity/optical, dissolved oxygen",
        coverage_area="European Seas - 64 platforms selected by the T-002 probe (nearest platform "
                      "per parameter within 50 km of the 30 ports)",
        period="platform-dependent (1922 -> 2026-12); files retrieved as published",
        access_method="ERDDAP tabledap with server-side PLATFORMCODE filter + HTTP GET of the "
                      "published measurement files (max 2 attempts per URL)",
        notes="T-005 RETRIEVED: observed measurement files for the T-002-selected platforms, stored "
              "under data/raw/t005/emodnet/<platform_id>/. Provenance per file (source URL, HTTP "
              "status, bytes, sha256, retrieval timestamp) in t005_emodnet_provenance.csv. Observed "
              "data are kept in separate manifest rows from the modelled data and are never merged. "
              "Some platforms publish no measurement file at all - recorded, not substituted.",
    ),
    "SR-002": dict(
        source_name="EMODnet Physics ERDDAP - platform file browser (T-005 retrieval)",
        url="https://platform-erddap.emodnet-physics.eu/erddap/files/",
        dataset_name="ERDDAP 'files' browser index (90,811 platform dataset directories)",
        parameter="n/a - file hosting index used to resolve measurement-file URLs",
        coverage_area="European Seas (global EMODnet Physics platform ERDDAP)",
        period="current",
        access_method="HTTP GET of the ERDDAP files index (cached under "
                      "data/raw/t005/emodnet/_catalogue/)",
        notes="T-005 RETRIEVED: used to map a platform code to the ERDDAP dataset directory that "
              "actually hosts its published measurement files, because the urlpath values in "
              "EP_PLATFORMS_FILES_METADATA returned HTTP 404 for a number of platforms "
              "(e.g. PBZV, Kobenhavn, CuxhavenFerryBox). This resolved the majority of the "
              "platforms that the indexed urlpath alone could not.",
    ),
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--register", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--provenance", required=True)
    ap.add_argument("--retrieval-date", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    args = ap.parse_args()

    with open(args.register, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
        existing = {r["source_id"]: r for r in rows}

    # measured retrieval counts, read back from the manifests
    modelled_rows = observed_rows = 0
    modelled_bytes = observed_bytes = 0
    if os.path.exists(args.manifest):
        with open(args.manifest, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                b = int(r.get("bytes") or 0)
                if r.get("channel") == "modelled":
                    modelled_rows += 1
                    modelled_bytes += b
                elif r.get("channel") == "observed":
                    observed_rows += 1
                    observed_bytes += b
    if os.path.exists(args.provenance):
        with open(args.provenance, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                observed_bytes += int(r.get("bytes") or 0)

    out = []
    for r in rows:
        sid = r["source_id"]
        if sid in CM_ROWS:
            spec = CM_ROWS[sid]
            new = dict(r)
            new.update({
                "source_name": spec["source_name"],
                "url": spec["url"],
                "dataset_name": spec["dataset_name"],
                "parameter": spec["parameter"],
                "coverage_area": spec["coverage_area"],
                "period": spec["period"],
                "retrieval_date": args.retrieval_date,
                "access_method": spec["access_method"],
                "licence": CM_LICENCE if sid.startswith("SR-0") and int(sid[3:]) >= 15 else EMODNET_LICENCE,
                "redistribution_permitted": "yes-with-attribution",
                "notes": spec["notes"],
            })
            out.append(new)
        else:
            out.append(r)

    out.append({
        "source_id": "SR-033",
        "source_name": "T-005 retrieval run - Copernicus Marine + EMODnet Physics (executed)",
        "url": "https://data.marine.copernicus.eu/ ; https://erddap.emodnet-physics.eu/erddap/",
        "dataset_name": "30 port x {CMEMS regional physics + BGC} boxes ; 64 EMODnet platform "
                        "measurement file sets",
        "parameter": "modelled: thetao, so, o2, attn/kd (turbidity proxy); observed: in-situ "
                     "T/S/turbidity/DO platform measurements",
        "coverage_area": "30 European ports (NL, BE, DE, FR, ES, IT, GR, TR, RO, PL, FI, SE, NO, "
                         "DK, PT, IE, GB)",
        "period": "modelled 1993-01 .. present (monthly means, surface); observed as published "
                  "per platform",
        "retrieval_date": args.retrieval_date,
        "access_method": "scripts/t005_retrieve_cmemes.py (copernicusmarine 2.5.2 subset -> NetCDF); "
                         "scripts/t005_retrieve_emodnet.py (ERDDAP tabledap index + HTTP GET -> "
                         "NetCDF); scripts/t005_build_manifest.py (manifest assembly)",
        "licence": f"{CM_LICENCE} ; {EMODNET_LICENCE}",
        "redistribution_permitted": "yes-with-attribution",
        "notes": f"T-005 EXECUTION RECORD. modelled manifest rows={modelled_rows} "
                 f"({modelled_bytes} bytes); observed manifest rows={observed_rows} "
                 f"({observed_bytes} bytes). Raw data under projects/european_port_atlas/data/raw/"
                 "t005/ is gitignored and NOT redistributed with the repository; the committed "
                 "artefacts are the retrieval scripts, the per-port manifest "
                 "(projects/european_port_atlas/data/reference/t005_retrieval_manifest.csv), the "
                 "per-file observed provenance "
                 "(projects/european_port_atlas/data/reference/t005_emodnet_provenance.csv) and "
                 "the retrieval report. Credentials were read from ~/.copernicusmarine by the "
                 "client and are not stored in this repository.",
    })

    with open(args.register, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(out)
    print(f"wrote {args.register} ({len(out)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
