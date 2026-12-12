#!/usr/bin/env python3
"""
T-005 bulk retrieval — Copernicus Marine (CMEMS) MODELLED monthly-mean surface data.

Source (approved): Copernicus Marine Data Store (https://data.marine.copernicus.eu/),
accessed with the official `copernicusmarine` python client 2.5.2.

Execution spec: projects/european_port_atlas/documentation/data-availability-report.md
  §5.4  per-port product / dataset mapping
  §5.3  variables: so (salinity), thetao (potential temperature), o2 (dissolved oxygen),
        attn (NWS shelf) / kd (IBI) as turbidity PROXIES
  §5.5  time 1993-01-01 -> present, monthly means (*_P1M-m) only, surface only,
        small box per port (±0.25 deg, widening to ±0.6 / ±1.5 deg where the model
        masks the neighbourhood), grid-point coordinates + distance-from-port recorded

What this downloads (and what it is NOT):
  * Every value written here is a MODELLED value from a multi-year ocean reanalysis.
    It is never an in-port measurement (data-quality rules 4 and 7).
  * Monthly means only, surface level only, small per-port boxes.
  * `attn` (beam attenuation) and `kd` (diffuse attenuation) are turbidity PROXIES,
    labelled as such; they are not turbidity measurements.
  * Where the regional product publishes no optical variable (Mediterranean, Baltic,
    Black Sea BGC) that gap is recorded as `not_published` — it is NOT filled.

Authentication: the Copernicus Marine Data Store requires a registered account. The
client reads the credentials file automatically from ~/.copernicusmarine/. No
credential value is ever read, printed, logged or written by this script.

Usage:
    /tmp/cmvenv/bin/python projects/european_port_atlas/scripts/t005_retrieve_cmemes.py \
        --port-csv projects/european_port_atlas/data/reference/port_coordinates.csv \
        --out-root projects/european_port_atlas/data/raw/t005/cmemes \
        --manifest projects/european_port_atlas/data/reference/t005_retrieval_manifest.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import math
import os
import sys
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

# ---------------------------------------------------------------------------
# Per-port product mapping — data-availability-report.md §5.4
# ---------------------------------------------------------------------------
PHY = {
    "NWSHELF": {
        "product_id": "NWSHELF_MULTIYEAR_PHY_004_009",
        "temp": ("cmems_mod_nws_phy-t_my_7km-3D_P1M-m", "thetao"),
        "sal": ("cmems_mod_nws_phy-s_my_7km-3D_P1M-m", "so"),
        "resolution": "7 km (0.067 deg lon x 0.111 deg lat)",
        "start": "1993-01-01",
    },
    "BALTICSEA": {
        "product_id": "BALTICSEA_MULTIYEAR_PHY_003_011",
        "temp": ("cmems_mod_bal_phy_my_P1M-m", "thetao"),
        "sal": ("cmems_mod_bal_phy_my_P1M-m", "so"),   # same dataset -> one request
        "resolution": "2 km",
        "start": "1993-01-01",
    },
    "MEDSEA": {
        "product_id": "MEDSEA_MULTIYEAR_PHY_006_004",
        "temp": ("cmems_mod_med_phy-temp_my_4.2km_P1M-m", "thetao"),
        "sal": ("cmems_mod_med_phy-sal_my_4.2km_P1M-m", "so"),
        "resolution": "4.2 km (0.042 deg)",
        "start": "1987-01-01",   # §5.1: Mediterranean product starts 1987
    },
    "IBI": {
        "product_id": "IBI_MULTIYEAR_PHY_005_002",
        "temp": ("cmems_mod_ibi_phy-temp_my_0.027deg_P1M-m", "thetao"),
        "sal": ("cmems_mod_ibi_phy-sal_my_0.027deg_P1M-m", "so"),
        "resolution": "~2.7 km (0.027 deg)",
        "start": "1992-08-01",
    },
    "BLKSEA": {
        "product_id": "BLKSEA_MULTIYEAR_PHY_007_004",
        "temp": ("cmems_mod_blk_phy-temp_my_2.5km_P1M-m", "thetao"),
        "sal": ("cmems_mod_blk_phy-sal_my_2.5km_P1M-m", "so"),
        "resolution": "2.5 km (0.025 deg)",
        "start": "1993-01-01",
    },
}

BGC = {
    "NWSHELF": {
        "product_id": "NWSHELF_MULTIYEAR_BGC_004_011",
        "proxy": ("cmems_mod_nws_bgc-kd_my_7km-3D_P1M-m", "attn", "beam attenuation (turbidity proxy)"),
        "o2": ("cmems_mod_nws_bgc-o2_my_7km-3D_P1M-m", "o2", "dissolved oxygen"),
        "start": "1993-01-01",
    },
    "BALTICSEA": {
        "product_id": "BALTICSEA_MULTIYEAR_BGC_003_012",
        "proxy": None,     # no optical variable published for the Baltic BGC product
        "o2": ("cmems_mod_bal_bgc_my_P1M-m", "o2", "dissolved oxygen"),
        "start": "1993-01-01",
    },
    "MEDSEA": {
        "product_id": "MEDSEA_MULTIYEAR_BGC_006_008",
        "proxy": None,     # no optical variable published for the Mediterranean BGC product
        "o2": ("cmems_mod_med_bgc-bio_my_4.2km_P1M-m", "o2", "dissolved oxygen"),
        "start": "1999-01-01",   # Mediterranean BGC starts 1999-01
    },
    "IBI": {
        "product_id": "IBI_MULTIYEAR_BGC_005_003",
        "proxy": ("cmems_mod_ibi_bgc-optics_my_0.027deg_P1M-m", "kd", "diffuse attenuation (turbidity proxy)"),
        "o2": ("cmems_mod_ibi_bgc-o2_my_0.027deg_P1M-m", "o2", "dissolved oxygen"),
        "start": "1992-08-01",
    },
    "BLKSEA": {
        "product_id": "BLKSEA_MULTIYEAR_BGC_007_004",
        "proxy": None,     # no optical variable published for the Black Sea BGC product
        "o2": ("cmems_mod_blk_bgc-bio_my_2.5km_P1M-m", "o2", "dissolved oxygen"),
        "start": "1993-01-01",
    },
}

# §5.4 — port -> basin product
PORT_BASIN = {
    "NL-ROT": "NWSHELF", "BE-ANR": "NWSHELF", "DE-BRE": "NWSHELF", "FR-LHV": "NWSHELF",
    "GB-SOU": "NWSHELF", "IE-DUB": "NWSHELF", "IE-CORK": "NWSHELF",
    "DE-HAM": "BALTICSEA", "PL-GDN": "BALTICSEA", "PL-GDY": "BALTICSEA", "FI-HEL": "BALTICSEA",
    "SE-STO": "BALTICSEA", "SE-GOT": "BALTICSEA", "NO-OSL": "BALTICSEA", "DK-CPH": "BALTICSEA",
    "FR-MRS": "MEDSEA", "ES-BCN": "MEDSEA", "ES-VLC": "MEDSEA", "ES-ALG": "MEDSEA",
    "ES-TAR": "MEDSEA", "IT-GEN": "MEDSEA", "IT-TRS": "MEDSEA", "IT-VCE": "MEDSEA",
    "GR-PIR": "MEDSEA", "GR-SKG": "MEDSEA",
    "ES-BIL": "IBI", "PT-LIS": "IBI", "PT-SIN": "IBI",
    "TR-IST": "BLKSEA", "RO-CTN": "BLKSEA",
}

# T-002 probe geometry (§5.5) — the box half-width that yielded a wet model cell.
# Used as the starting box so we do not re-probe; widened further only if the
# downloaded box turns out to contain no non-masked cell.
PROBE_HALF_DEG = {
    "NL-ROT": 0.25, "BE-ANR": 0.6, "DE-HAM": 0.6, "DE-BRE": 0.25, "FR-LHV": 0.25,
    "FR-MRS": 0.25, "ES-BCN": 0.25, "ES-VLC": 0.25, "ES-BIL": 0.25, "ES-ALG": 0.25,
    "ES-TAR": 0.25, "IT-GEN": 0.25, "IT-TRS": 0.25, "IT-VCE": 0.25, "GR-PIR": 0.25,
    "GR-SKG": 0.25, "TR-IST": 0.25, "RO-CTN": 0.25, "PL-GDN": 0.25, "PL-GDY": 0.25,
    "FI-HEL": 0.25, "SE-STO": 0.25, "SE-GOT": 1.5, "NO-OSL": 1.5, "DK-CPH": 1.5,
    "PT-LIS": 0.25, "PT-SIN": 0.25, "IE-DUB": 0.25, "IE-CORK": 0.25, "GB-SOU": 0.25,
}

# Per-port stop threshold: if a port's cumulative modelled download exceeds this
# (bytes) the port is stopped and reported (task constraint ~2 GB).
PORT_BYTE_CAP = 2 * 1024**3

MANIFEST_FIELDS = [
    "port_id", "port_name", "country", "latitude", "longitude",
    "channel", "product_id", "dataset_id", "variables", "parameter_role",
    "time_start", "time_end", "n_time_steps", "bytes", "file",
    "grid_point_lat", "grid_point_lon", "distance_from_port_km",
    "box_half_deg", "depth_m", "status", "notes", "retrieval_date",
]

log = logging.getLogger("t005_cmemes")

# Repository root = four levels up from this script (scripts -> european_port_atlas
# -> projects -> repo root). Used only to make manifest paths repo-relative.
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         os.pardir, os.pardir, os.pardir))


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _depth_fallback(exc: Exception) -> float | None:
    """Parse the shallowest available depth from a CoordinatesOutOfDatasetBounds error.

    The client message looks like:
      Some of your subset selection [0.0, 0.0] for the depth dimension exceed the
      dataset coordinates [1.0182366371154785, 5754.0439453125]
    The first coordinate is the shallowest level of the dataset; requesting exactly
    that level keeps the download surface-only (no full 3-D column).
    """
    msg = str(exc)
    if "depth dimension" not in msg and "CoordinatesOutOfDatasetBounds" not in msg:
        return None
    if "[" not in msg or "]" not in msg:
        return None
    try:
        coords = msg[msg.index("dataset coordinates [") + len("dataset coordinates ["):]
        coords = coords[: coords.index("]")]
        lo = float(coords.split(",")[0])
    except (ValueError, IndexError):
        return None
    if 0 < lo < 100:
        return lo
    return None


def fetch_subset(cm, dataset_id, variables, lat, lon, half_deg, start, end, out_nc):
    """One Copernicus Marine subset request with retry/backoff. Returns depth used."""
    common = dict(
        dataset_id=dataset_id,
        variables=list(variables),
        coordinates_selection_method="inside",
        minimum_longitude=lon - half_deg, maximum_longitude=lon + half_deg,
        minimum_latitude=lat - half_deg, maximum_latitude=lat + half_deg,
        start_datetime=start, end_datetime=end,
        output_filename=out_nc, overwrite=True, file_format="netcdf",
        disable_progress_bar=True,
    )
    depth_used = 0.0
    attempt = 0
    while attempt < 4:
        attempt += 1
        try:
            if depth_used == 0.0:
                cm.subset(minimum_depth=0, maximum_depth=0, **common)
            else:
                cm.subset(minimum_depth=depth_used, maximum_depth=depth_used, **common)
            return depth_used
        except Exception as exc:  # noqa: BLE001
            fb = _depth_fallback(exc)
            if fb is not None and depth_used == 0.0:
                log.info("depth 0 not available for %s -> using shallowest level %.4f m",
                         dataset_id, fb)
                depth_used = fb
                continue
            transient = any(t in str(exc) for t in
                            ("429", "Too Many Requests", "503", "502", "504", "timed out",
                             "Timeout", "Connection", "Temporarily unavailable"))
            if transient and attempt < 4:
                wait = 20 * attempt
                log.warning("transient error (%s) for %s — retry in %ss",
                            type(exc).__name__, dataset_id, wait)
                time.sleep(wait)
                continue
            raise


def nearest_wet(ds, var, lat, lon):
    """Nearest non-masked (non-NaN) grid cell of `var` and its distance from the port.

    The variable is reduced over time (a cell counts as wet if it carries a value in
    any month) and over depth (shallowest level only). The returned grid point is the
    MODEL grid cell used as the port's representative cell — it is never presented
    as an in-port measurement (data-quality rule 7).
    """
    if var not in ds.data_vars:
        return None
    da = ds[var]
    if "depth" in da.dims:
        da = da.isel(depth=0)
    wet = da.notnull()
    if "time" in wet.dims:
        wet = wet.any(dim="time")
    wet = wet.values
    lats = da["latitude"].values
    lons = da["longitude"].values
    best = None
    for i, la in enumerate(lats):
        for j, lo in enumerate(lons):
            if not bool(wet[i, j]):
                continue
            d = haversine_km(lat, lon, float(la), float(lo))
            if best is None or d < best[0]:
                best = (d, float(la), float(lo))
    return best


def do_port(cm, port, out_root, start_default, end, overwrite):
    """Retrieve every dataset for one port. Returns a list of manifest rows."""
    pid = port["port_id"]
    lat, lon = float(port["latitude"]), float(port["longitude"])
    basin = PORT_BASIN.get(pid)
    rows = []
    port_dir = os.path.join(out_root, pid)
    os.makedirs(port_dir, exist_ok=True)
    if basin is None:
        return [{
            "port_id": pid, "port_name": port["port_name"], "country": port["country"],
            "latitude": port["latitude"], "longitude": port["longitude"],
            "channel": "modelled", "product_id": "", "dataset_id": "", "variables": "",
            "parameter_role": "", "time_start": "", "time_end": "", "n_time_steps": "",
            "bytes": 0, "file": "", "grid_point_lat": "", "grid_point_lon": "",
            "distance_from_port_km": "", "box_half_deg": "", "depth_m": "",
            "status": "failed", "notes": "no product mapping in §5.4",
            "retrieval_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        }]

    phy, bgc = PHY[basin], BGC[basin]
    half_deg = PROBE_HALF_DEG.get(pid, 0.25)
    port_bytes = 0

    # request list: (dataset_id, variables, role, product_id, start)
    requests = []
    t_ds, t_var = phy["temp"]
    s_ds, s_var = phy["sal"]
    if t_ds == s_ds:
        requests.append((t_ds, [t_var, s_var], "temperature+salinity", phy["product_id"], phy["start"]))
    else:
        requests.append((t_ds, [t_var], "temperature", phy["product_id"], phy["start"]))
        requests.append((s_ds, [s_var], "salinity", phy["product_id"], phy["start"]))
    if bgc["proxy"]:
        p_ds, p_var, p_desc = bgc["proxy"]
        requests.append((p_ds, [p_var], f"turbidity_proxy({p_var}: {p_desc})",
                         bgc["product_id"], bgc["start"]))
    else:
        rows.append({
            "port_id": pid, "port_name": port["port_name"], "country": port["country"],
            "latitude": port["latitude"], "longitude": port["longitude"],
            "channel": "modelled", "product_id": bgc["product_id"], "dataset_id": "",
            "variables": "", "parameter_role": "turbidity_proxy", "time_start": "",
            "time_end": "", "n_time_steps": "", "bytes": 0, "file": "",
            "grid_point_lat": "", "grid_point_lon": "", "distance_from_port_km": "",
            "box_half_deg": half_deg, "depth_m": "",
            "status": "not_published",
            "notes": f"{bgc['product_id']} publishes no optical/turbidity variable "
                     "(data-availability-report.md §2.3 / SR-023) — gap reported, not filled",
            "retrieval_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        })
    o_ds, o_var, o_desc = bgc["o2"]
    requests.append((o_ds, [o_var], f"dissolved_oxygen({o_var})", bgc["product_id"], bgc["start"]))

    for dataset_id, variables, role, product_id, product_start in requests:
        # §5.1: requested window is 1993-01-01 -> present; the Mediterranean
        # physics product starts in 1987, so it is retrieved from its own start.
        start = product_start if product_start < start_default else start_default
        fname = f"cm_{pid}_{dataset_id}.nc"
        out_nc = os.path.join(port_dir, fname)
        row = {
            "port_id": pid, "port_name": port["port_name"], "country": port["country"],
            "latitude": port["latitude"], "longitude": port["longitude"],
            "channel": "modelled", "product_id": product_id, "dataset_id": dataset_id,
            "variables": ";".join(variables), "parameter_role": role,
            "time_start": "", "time_end": "", "n_time_steps": "", "bytes": 0,
            "file": os.path.relpath(out_nc, REPO_ROOT),
            "grid_point_lat": "", "grid_point_lon": "", "distance_from_port_km": "",
            "box_half_deg": half_deg, "depth_m": "",
            "status": "pending", "notes": "",
            "retrieval_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        }
        if os.path.exists(out_nc) and os.path.getsize(out_nc) > 0 and not overwrite:
            log.info("%s | %s | reusing existing file", pid, dataset_id)
            row["status"] = "reused_existing"
        try:
            depth_used = 0.0
            if row["status"] != "reused_existing":
                depth_used = fetch_subset(cm, dataset_id, variables, lat, lon,
                                          half_deg, start, end, out_nc)
            row["depth_m"] = f"{depth_used:.4f}"
            size = os.path.getsize(out_nc)
            port_bytes += size
            row["bytes"] = size
            import xarray as xr
            ds = xr.open_dataset(out_nc, engine="h5netcdf")
            tdim = "time" if "time" in ds.dims else None
            if tdim:
                row["time_start"] = str(ds["time"].values[0])[:10]
                row["time_end"] = str(ds["time"].values[-1])[:10]
                row["n_time_steps"] = int(ds.sizes[tdim])
            for var in variables:
                nw = nearest_wet(ds, var, lat, lon)
                if nw:
                    row["grid_point_lat"] = f"{nw[1]:.6f}"
                    row["grid_point_lon"] = f"{nw[2]:.6f}"
                    row["distance_from_port_km"] = f"{nw[0]:.2f}"
                    break
            ds.close()
            if row["grid_point_lat"] == "":
                # no non-masked cell in this box -> widen (0.25 -> 0.6 -> 1.5)
                for wider in (0.6, 1.5):
                    if wider <= half_deg:
                        continue
                    log.info("%s | %s | no wet cell at +/-%.2f deg, widening to +/-%.2f",
                             pid, dataset_id, half_deg, wider)
                    fetch_subset(cm, dataset_id, variables, lat, lon, wider, start, end, out_nc)
                    half_deg = wider
                    row["box_half_deg"] = half_deg
                    row["bytes"] = os.path.getsize(out_nc)
                    port_bytes = row["bytes"] + sum(
                        int(r.get("bytes") or 0) for r in rows if r.get("status") == "ok")
                    ds = xr.open_dataset(out_nc, engine="h5netcdf")
                    for var in variables:
                        nw = nearest_wet(ds, var, lat, lon)
                        if nw:
                            row["grid_point_lat"] = f"{nw[1]:.6f}"
                            row["grid_point_lon"] = f"{nw[2]:.6f}"
                            row["distance_from_port_km"] = f"{nw[0]:.2f}"
                            break
                    ds.close()
                    if row["grid_point_lat"]:
                        break
            row["status"] = "ok" if row["grid_point_lat"] else "ok_all_masked"
            if row["status"] == "ok_all_masked":
                row["notes"] = ("downloaded but every cell in the box is land/masked; "
                                "no grid point, distance undefined")
            log.info("%s | %s | %s | %d bytes | grid=(%s, %s) d=%s km",
                     pid, dataset_id, row["status"], row["bytes"],
                     row["grid_point_lat"], row["grid_point_lon"],
                     row["distance_from_port_km"])
        except Exception as exc:  # noqa: BLE001
            row["status"] = "failed"
            row["notes"] = f"{type(exc).__name__}: {str(exc)[:220]}"
            log.error("%s | %s | FAILED | %s", pid, dataset_id, row["notes"])
            log.debug(traceback.format_exc())
        if port_bytes > PORT_BYTE_CAP:
            row["notes"] = (row["notes"] + " | port byte cap reached, further datasets "
                            "for this port skipped").strip(" |")
            log.error("%s | port byte cap (%d bytes) reached — stopping port",
                      pid, PORT_BYTE_CAP)
            rows.append(row)
            break
        rows.append(row)
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port-csv", required=True)
    ap.add_argument("--out-root", required=True)
    ap.add_argument("--manifest", required=True,
                    help="modelled-only manifest CSV (t005_modelled_manifest.csv); the combined "
                         "per-port manifest is assembled by t005_build_manifest.py")
    ap.add_argument("--start", default="1993-01-01")
    ap.add_argument("--end", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    os.makedirs(args.out_root, exist_ok=True)
    log_path = os.path.join(args.out_root, "progress.log")
    os.makedirs(os.path.dirname(os.path.abspath(args.manifest)), exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(log_path), logging.StreamHandler(sys.stdout)],
    )
    log.info("=== T-005 CMEMS retrieval start %s | start=%s end=%s workers=%d ===",
             datetime.now(timezone.utc).isoformat(), args.start, args.end, args.workers)

    with open(args.port_csv, newline="", encoding="utf-8") as fh:
        ports = list(csv.DictReader(fh))

    import copernicusmarine as cm

    all_rows = []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(do_port, cm, p, args.out_root, args.start, args.end,
                          args.overwrite): p for p in ports}
        for fut in as_completed(futs):
            p = futs[fut]
            try:
                rows = fut.result()
            except Exception as exc:  # noqa: BLE001
                log.error("%s | port-level failure: %s", p["port_id"], exc)
                rows = [{
                    "port_id": p["port_id"], "port_name": p["port_name"],
                    "country": p["country"], "latitude": p["latitude"],
                    "longitude": p["longitude"], "channel": "modelled",
                    "product_id": "", "dataset_id": "", "variables": "",
                    "parameter_role": "", "time_start": "", "time_end": "",
                    "n_time_steps": "", "bytes": 0, "file": "", "grid_point_lat": "",
                    "grid_point_lon": "", "distance_from_port_km": "",
                    "box_half_deg": "", "depth_m": "", "status": "failed",
                    "notes": f"port-level failure {type(exc).__name__}: {str(exc)[:220]}",
                    "retrieval_date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                }]
            all_rows.extend(rows)
            # rewrite the manifest incrementally so an interrupted run keeps its evidence
            order = {p["port_id"]: i for i, p in enumerate(ports)}
            all_rows.sort(key=lambda r: (order.get(r["port_id"], 99), r["dataset_id"]))
            with open(args.manifest, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=MANIFEST_FIELDS, extrasaction="ignore")
                w.writeheader()
                w.writerows(all_rows)
            log.info("manifest updated: %d rows", len(all_rows))

    ok = sum(1 for r in all_rows if r["status"] in ("ok", "reused_existing"))
    total = sum(int(r.get("bytes") or 0) for r in all_rows)
    log.info("=== T-005 CMEMS retrieval done | rows=%d ok=%d bytes=%d ===",
             len(all_rows), ok, total)
    summary = {"rows": len(all_rows), "ok": ok, "bytes": total,
               "end": datetime.now(timezone.utc).isoformat()}
    with open(os.path.join(args.out_root, "cmemes_run_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
