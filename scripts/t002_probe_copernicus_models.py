#!/usr/bin/env python3
"""
T-002 survey probe: Copernicus Marine model-grid availability near each candidate port.

Source (approved): Copernicus Marine Service (https://data.marine.copernicus.eu/),
accessed through the official `copernicusmarine` python client
(https://pypi.org/project/copernicusmarine/).

What is measured here (and what is NOT):
  * This probe touches **MODELLED** fields only. The Copernicus Marine
    "MULTIYEAR" physical reanalysis products are ocean-model outputs with data
    assimilation; every value returned here is a model value and must be
    labelled as such (data-quality rule 4 and 7).
  * For every port the probe retrieves one small box (default +/-0.25 deg) at
    the surface for a single month, and reports the nearest **non-masked**
    (non-NaN) model grid point, its distance from the port, and the value(s)
    found there. It also records whether the port position itself is wet
    (non-masked) in the model.
  * Nothing is averaged across time or space and no gap is filled.

Authentication: the Copernicus Marine Data Store requires a free registered
account. Credentials are read from the standard
`~/.copernicusmarine/.copernicusmarine-credentials` file (or the
COPERNICUSMARINE_USERNAME / COPERNICUSMARINE_PASSWORD environment variables).
No credentials are stored in this repository.

Usage:
    python3 t002_probe_copernicus_models.py \
        --port-csv projects/european_port_atlas/data/reference/port_coordinates.csv \
        --out-csv  projects/european_port_atlas/data/raw/t002/copernicus_model_probe.csv \
        --month 2020-07
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import time
from datetime import datetime, timedelta, timezone

# ---------------------------------------------------------------------------
# Regional model selection.
#
# Each port is assigned the regional reanalysis whose published STAC bounding
# box contains the port and whose domain is the correct basin. Product IDs and
# dataset IDs were taken from the live STAC catalogue
# (https://stac.marine.copernicus.eu/metadata/catalog.stac.json) and from
# `copernicusmarine.describe(product_id=...)`.
# ---------------------------------------------------------------------------
PRODUCTS = {
    "NWSHELF": {
        "product_id": "NWSHELF_MULTIYEAR_PHY_004_009",
        "temp_dataset": "cmems_mod_nws_phy-t_my_7km-3D_P1M-m",
        "sal_dataset": "cmems_mod_nws_phy-s_my_7km-3D_P1M-m",
        "temp_var": "thetao", "sal_var": "so",
        "bbox": (-19.888889, 40.066666, 12.999672, 65.001251),
        "resolution": "7 km (0.067 deg lon x 0.111 deg lat)",
        "period": "1993-01 .. 2026-10 (monthly means)",
        "bgc_product_id": "NWSHELF_MULTIYEAR_BGC_004_011",
        "bgc_kd_dataset": "cmems_mod_nws_bgc-kd_my_7km-3D_P1M-m", "bgc_kd_var": "attn",
        "bgc_o2_dataset": "cmems_mod_nws_bgc-o2_my_7km-3D_P1M-m", "bgc_o2_var": "o2",
        "bgc_period": "1993-01 .. 2026-09 (monthly means)",
    },
    "IBI": {
        "product_id": "IBI_MULTIYEAR_PHY_005_002",
        "temp_dataset": "cmems_mod_ibi_phy-temp_my_0.027deg_P1M-m",
        "sal_dataset": "cmems_mod_ibi_phy-sal_my_0.027deg_P1M-m",
        "temp_var": "thetao", "sal_var": "so",
        "bbox": (-19.082842, 26.0, 5.084567, 56.082943),
        "resolution": "~2.7 km (0.027 deg x 0.027 deg)",
        "period": "1992-08 .. 2026-09 (monthly means)",
        "bgc_product_id": "IBI_MULTIYEAR_BGC_005_003",
        "bgc_kd_dataset": "cmems_mod_ibi_bgc-optics_my_0.027deg_P1M-m", "bgc_kd_var": "kd",
        "bgc_o2_dataset": "cmems_mod_ibi_bgc-o2_my_0.027deg_P1M-m", "bgc_o2_var": "o2",
        "bgc_period": "1992-08 .. 2026-09 (monthly means)",
    },
    "MEDSEA": {
        "product_id": "MEDSEA_MULTIYEAR_PHY_006_004",
        "temp_dataset": "cmems_mod_med_phy-temp_my_4.2km_P1M-m",
        "sal_dataset": "cmems_mod_med_phy-sal_my_4.2km_P1M-m",
        "temp_var": "thetao", "sal_var": "so",
        "bbox": (-6.0, 30.1875, 36.291668, 45.979168),
        "resolution": "4.2 km (0.042 deg x 0.042 deg)",
        "period": "1987-01 .. 2026-11 (monthly means)",
        "bgc_product_id": "MEDSEA_MULTIYEAR_BGC_006_008",
        "bgc_kd_dataset": None, "bgc_kd_var": None,
        "bgc_o2_dataset": "cmems_mod_med_bgc-bio_my_4.2km_P1M-m", "bgc_o2_var": "o2",
        "bgc_period": "1999-01 .. 2026-10 (monthly means)",
    },
    "BALTICSEA": {
        "product_id": "BALTICSEA_MULTIYEAR_PHY_003_011",
        "temp_dataset": "cmems_mod_bal_phy_my_P1M-m",
        "sal_dataset": "cmems_mod_bal_phy_my_P1M-m",
        "temp_var": "thetao", "sal_var": "so",
        "bbox": (9.041533, 53.008293, 30.207986, 65.891418),
        "resolution": "2 km",
        "period": "1993-01 .. 2026-09 (monthly means)",
        "bgc_product_id": "BALTICSEA_MULTIYEAR_BGC_003_012",
        "bgc_kd_dataset": None, "bgc_kd_var": None,
        "bgc_o2_dataset": "cmems_mod_bal_bgc_my_P1M-m", "bgc_o2_var": "o2",
        "bgc_period": "1993-01 .. 2026-09 (monthly means)",
    },
    "BLKSEA": {
        "product_id": "BLKSEA_MULTIYEAR_PHY_007_004",
        "temp_dataset": "cmems_mod_blk_phy-temp_my_2.5km_P1M-m",
        "sal_dataset": "cmems_mod_blk_phy-sal_my_2.5km_P1M-m",
        "temp_var": "thetao", "sal_var": "so",
        "bbox": (27.0, 40.5, 42.0, 47.5),
        "resolution": "2.5 km (0.025 deg x 0.025 deg)",
        "period": "1993-01 .. 2026-10 (monthly means)",
        "bgc_product_id": "BLKSEA_MULTIYEAR_BGC_007_005",
        "bgc_kd_dataset": None, "bgc_kd_var": None,
        "bgc_o2_dataset": "cmems_mod_blk_bgc-bio_my_2.5km_P1M-m", "bgc_o2_var": "o2",
        "bgc_period": "1993-01 .. 2026-10 (monthly means)",
    },
    "GLOBAL": {
        "product_id": "GLOBAL_MULTIYEAR_PHY_001_030",
        "temp_dataset": "cmems_mod_glo_phy_my_0.083deg_P1M-m",
        "sal_dataset": "cmems_mod_glo_phy_my_0.083deg_P1M-m",
        "temp_var": "thetao", "sal_var": "so",
        "bbox": (-180.0, -80.0, 179.916672, 90.0),
        "resolution": "1/12 deg (~8 km)",
        "period": "1993-01 .. 2026-10 (monthly means)",
        "bgc_product_id": "GLOBAL_MULTIYEAR_BGC_001_029",
        "bgc_kd_dataset": None, "bgc_kd_var": None,
        "bgc_o2_dataset": "cmems_mod_glo_bgc_my_0.25deg_P1M-m", "bgc_o2_var": "o2",
        "bgc_period": "1993-01 .. 2026-09 (monthly means)",
    },
}

# port_id -> ordered list of candidate regional products.
# The first entry is the primary basin product; the fallbacks are used only
# when the primary masks the whole port neighbourhood as land (e.g. the
# North-West Shelf model has no water cells over the Kattegat, the German
# Bight estuaries or the Danish straits).
PORT_BASIN = {
    "NL-ROT": ["NWSHELF"], "BE-ANR": ["NWSHELF"], "DE-HAM": ["NWSHELF", "BALTICSEA"],
    "DE-BRE": ["NWSHELF"], "FR-LHV": ["NWSHELF"],
    "GB-SOU": ["NWSHELF"], "IE-DUB": ["NWSHELF"], "IE-CORK": ["NWSHELF"],
    "SE-GOT": ["BALTICSEA", "NWSHELF"], "NO-OSL": ["BALTICSEA", "NWSHELF"],
    "DK-CPH": ["BALTICSEA", "NWSHELF"],
    "ES-BIL": ["IBI"], "PT-LIS": ["IBI"], "PT-SIN": ["IBI"],
    "FR-MRS": ["MEDSEA"], "ES-BCN": ["MEDSEA"], "ES-VLC": ["MEDSEA"], "ES-ALG": ["MEDSEA"],
    "ES-TAR": ["MEDSEA"], "IT-GEN": ["MEDSEA"], "IT-TRS": ["MEDSEA"], "IT-VCE": ["MEDSEA"],
    "GR-PIR": ["MEDSEA"], "GR-SKG": ["MEDSEA"],
    "TR-IST": ["BLKSEA"], "RO-CTN": ["BLKSEA"],
    "PL-GDN": ["BALTICSEA"], "PL-GDY": ["BALTICSEA"], "FI-HEL": ["BALTICSEA"], "SE-STO": ["BALTICSEA"],
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def probe_box(cm, dataset_id, variables, lat, lon, half_deg, month, out_csv):
    """Download one small surface box and return the parsed frame.

    Some regional reanalysis products have no depth level exactly at 0 m
    (e.g. the Mediterranean product starts at 1.018 m). Requesting depth 0
    then raises CoordinatesOutOfDatasetBounds, so the probe falls back to
    retrieving the whole column and keeps the shallowest level.
    """
    import pandas as pd
    d0 = datetime.strptime(month + "-01", "%Y-%m-%d")
    d1 = (d0.replace(day=28) + timedelta(days=4)).replace(day=1)
    common = dict(
        dataset_id=dataset_id,
        variables=variables,
        coordinates_selection_method="inside",
        minimum_longitude=lon - half_deg, maximum_longitude=lon + half_deg,
        minimum_latitude=lat - half_deg, maximum_latitude=lat + half_deg,
        start_datetime=d0.strftime("%Y-%m-%d"), end_datetime=d1.strftime("%Y-%m-%d"),
        output_filename=out_csv, overwrite=True, file_format="csv", disable_progress_bar=True,
    )
    try:
        cm.subset(minimum_depth=0, maximum_depth=0, **common)
    except Exception as exc:  # noqa: BLE001
        if "depth dimension" not in str(exc):
            raise
        cm.subset(**common)
    df = pd.read_csv(out_csv)
    if "depth" in df.columns and df["depth"].nunique() > 1:
        df = df[df["depth"] == df["depth"].min()]
    return df


def nearest_wet(df, var, lat, lon):
    """Return (distance_km, lat, lon, value) of the nearest non-NaN cell."""
    sub = df[df[var].notna()]
    if sub.empty:
        return None
    best = None
    for _, row in sub.iterrows():
        d = haversine_km(lat, lon, float(row["latitude"]), float(row["longitude"]))
        if best is None or d < best[0]:
            best = (d, float(row["latitude"]), float(row["longitude"]), float(row[var]))
    return best


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port-csv", required=True)
    ap.add_argument("--out-csv", required=True)
    ap.add_argument("--raw-dir", required=True)
    ap.add_argument("--month", default="2020-07")
    ap.add_argument("--half-deg", type=float, default=0.25)
    ap.add_argument("--retrieval-date", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    args = ap.parse_args()
    os.makedirs(args.raw_dir, exist_ok=True)

    import copernicusmarine as cm

    with open(args.port_csv, newline="", encoding="utf-8") as fh:
        ports = list(csv.DictReader(fh))

    fields = [
        "port_id", "port_name", "country", "latitude", "longitude", "basin",
        "model_product_id", "model_temp_dataset", "model_sal_dataset",
        "model_resolution", "model_period", "model_probe_half_deg",
        "model_temp_grid_distance_km", "model_temp_grid_lat", "model_temp_grid_lon",
        "model_temp_value", "model_temp_units",
        "model_sal_grid_distance_km", "model_sal_grid_lat", "model_sal_grid_lon",
        "model_sal_value", "model_sal_units",
        "model_port_cell_wet", "model_port_cell_note",
        "bgc_product_id", "bgc_kd_dataset", "bgc_kd_var",
        "bgc_kd_grid_distance_km", "bgc_kd_value", "bgc_kd_error",
        "bgc_o2_dataset", "bgc_o2_var",
        "bgc_o2_grid_distance_km", "bgc_o2_value", "bgc_o2_error",
        "status", "retrieval_date", "probe_month",
    ]
    rows = []
    for p in ports:
        pid = p["port_id"]
        candidates = PORT_BASIN.get(pid, ["GLOBAL"])
        basin = candidates[0]
        cfg = PRODUCTS[basin]
        lat, lon = float(p["latitude"]), float(p["longitude"])
        row = {k: "" for k in fields}
        row.update(
            port_id=pid, port_name=p["port_name"], country=p["country"],
            latitude=p["latitude"], longitude=p["longitude"], basin=basin,
            model_product_id=cfg["product_id"],
            model_temp_dataset=cfg["temp_dataset"], model_sal_dataset=cfg["sal_dataset"],
            model_resolution=cfg["resolution"], model_period=cfg["period"],
            bgc_product_id=cfg["bgc_product_id"],
            bgc_kd_dataset=cfg["bgc_kd_dataset"] or "", bgc_kd_var=cfg["bgc_kd_var"] or "",
            bgc_o2_dataset=cfg["bgc_o2_dataset"], bgc_o2_var=cfg["bgc_o2_var"],
            retrieval_date=args.retrieval_date, probe_month=args.month,
        )
        try:
            temp_vars = [cfg["temp_var"]]
            if cfg["sal_dataset"] == cfg["temp_dataset"]:
                temp_vars.append(cfg["sal_var"])
            best = None
            used_half = args.half_deg
            used_cfg = cfg
            for cand in candidates:
                ccfg = PRODUCTS[cand]
                cvars = [ccfg["temp_var"]]
                if ccfg["sal_dataset"] == ccfg["temp_dataset"]:
                    cvars.append(ccfg["sal_var"])
                temp_csv = os.path.join(args.raw_dir, f"cm_{pid}_T.csv")
                df = probe_box(cm, ccfg["temp_dataset"], cvars, lat, lon,
                               args.half_deg, args.month, temp_csv)
                cand_best = nearest_wet(df, ccfg["temp_var"], lat, lon)
                # Widen the search box when the model masks the whole port
                # neighbourhood as land (estuaries, fjords, narrow straits).
                for wider in (0.6, 1.5):
                    if cand_best:
                        break
                    used_half = wider
                    temp_csv = os.path.join(args.raw_dir, f"cm_{pid}_T.csv")
                    df = probe_box(cm, ccfg["temp_dataset"], cvars, lat, lon,
                                   wider, args.month, temp_csv)
                    cand_best = nearest_wet(df, ccfg["temp_var"], lat, lon)
                if cand_best and (best is None or cand_best[0] < best[0]):
                    best = cand_best
                    used_cfg = ccfg
                    best_df = df
            cfg = used_cfg
            df = best_df
            row["basin"] = cfg["product_id"].split("_")[0]
            row["model_product_id"] = cfg["product_id"]
            row["model_temp_dataset"] = cfg["temp_dataset"]
            row["model_sal_dataset"] = cfg["sal_dataset"]
            row["model_resolution"] = cfg["resolution"]
            row["model_period"] = cfg["period"]
            row["bgc_product_id"] = cfg["bgc_product_id"]
            row["bgc_kd_dataset"] = cfg["bgc_kd_dataset"] or ""
            row["bgc_kd_var"] = cfg["bgc_kd_var"] or ""
            row["bgc_o2_dataset"] = cfg["bgc_o2_dataset"]
            row["bgc_o2_var"] = cfg["bgc_o2_var"]
            if best:
                row["model_temp_grid_distance_km"] = round(best[0], 2)
                row["model_temp_grid_lat"] = best[1]
                row["model_temp_grid_lon"] = best[2]
                row["model_temp_value"] = best[3]
                row["model_temp_units"] = "degC (model)"
            row["model_probe_half_deg"] = used_half
            # sal: use the sal dataset when it is a different dataset id
            if cfg["sal_dataset"] != cfg["temp_dataset"]:
                sal_csv = os.path.join(args.raw_dir, f"cm_{pid}_S.csv")
                dfs = probe_box(cm, cfg["sal_dataset"], [cfg["sal_var"]], lat, lon,
                                used_half, args.month, sal_csv)
            else:
                dfs = df
            bs = nearest_wet(dfs, cfg["sal_var"], lat, lon)
            if bs:
                row["model_sal_grid_distance_km"] = round(bs[0], 2)
                row["model_sal_grid_lat"] = bs[1]
                row["model_sal_grid_lon"] = bs[2]
                row["model_sal_value"] = bs[3]
                row["model_sal_units"] = "PSU (model)"
            # Is the port cell itself wet (non-masked) in the model?
            at_port = df[(df["latitude"].sub(lat).abs() < 0.02) &
                         (df["longitude"].sub(lon).abs() < 0.02)]
            if at_port.empty:
                row["model_port_cell_wet"] = "no_cell"
                row["model_port_cell_note"] = "no model grid cell within 0.02 deg of port position"
            elif at_port[cfg["temp_var"]].notna().any():
                row["model_port_cell_wet"] = "yes"
                row["model_port_cell_note"] = "model grid cell at port position is wet (non-masked)"
            else:
                row["model_port_cell_wet"] = "masked"
                row["model_port_cell_note"] = "model grid cell at port position is land/masked"
            row["status"] = "ok"

            # --- BGC probes: optical attenuation (turbidity proxy) and oxygen ---
            # Only run for the regional product actually used above, and only
            # if that product publishes the variable.
            for key, dsid, var in (("bgc_kd", cfg["bgc_kd_dataset"], cfg["bgc_kd_var"]),
                                   ("bgc_o2", cfg["bgc_o2_dataset"], cfg["bgc_o2_var"])):
                if not dsid or not var:
                    continue
                try:
                    bgc_csv = os.path.join(args.raw_dir, f"cm_{pid}_{key}.csv")
                    dfb = probe_box(cm, dsid, [var], lat, lon, used_half, args.month, bgc_csv)
                    b = nearest_wet(dfb, var, lat, lon)
                    if b:
                        row[f"{key}_grid_distance_km"] = round(b[0], 2)
                        row[f"{key}_value"] = b[3]
                except Exception as exc:  # noqa: BLE001
                    row[f"{key}_error"] = f"{type(exc).__name__}:{exc}"[:160]
        except Exception as exc:  # noqa: BLE001
            row["status"] = f"error:{type(exc).__name__}:{exc}"[:180]
        rows.append(row)
        print(f"{pid:8s} {p['port_name']:14s} {basin:10s} {row['status'][:40]:40s} "
              f"T@{row['model_temp_grid_distance_km']} S@{row['model_sal_grid_distance_km']}", flush=True)
        time.sleep(1)

    with open(args.out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {args.out_csv} ({len(rows)} ports)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
