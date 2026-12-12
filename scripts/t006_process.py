#!/usr/bin/env python
"""T-006: Harmonise T-005 retrieved CMEMS modelled and EMODnet observed data
into three analytical datasets for the European Port Water Intelligence Atlas.

Design rules (per shared/quality_control/data-quality-rules.md):
- Channels are NEVER merged: every record carries `channel` in {MODELLED, OBSERVED}.
- Model grid points are offshore/near-port, never in-port: exact coordinates and
  `distance_from_port_km` are carried on every record.
- Moving in-situ platforms (drifting buoys, ships, FerryBoxes, gliders, Argo floats,
  Saildrones, CTD cruises) are filtered per timestamp to observations actually within
  `MAX_PORT_RADIUS_KM` (60.0 km) of the target port so mid-ocean readings are never
  attributed to a European port. Out-of-radius counts are logged, never hidden.
- Missing depths (NaN) on coastal moorings/tide gauges are preserved cleanly (never
  silently dropped by groupby) and labelled `depth_layer = unspecified_depth`.
  Depths > 15 m (deep Argo/glider profiles) are separated as `subsurface_gt15m`
  so deep water never contaminates BWMS surface-intake summaries (`surface_le15m`).
- Raw values are never altered; unit heterogeneity (e.g. DOX1 ml/l vs DOXY mmole/m3)
  is preserved explicitly and anomaly flagging runs within (channel, standard_variable, unit).
- Outliers (3x IQR rule) are flagged (`anomaly_flag = outlier_iqr3`), never deleted,
  and their quantitative effect on means is reported in `port_environmental_summary.csv`.

Inputs  (read-only): data/reference/t005_retrieval_manifest.csv
                      data/reference/port_coordinates.csv
                      data/raw/t005/cmemes/<port_id>/*.nc
                      data/raw/t005/emodnet/<platform>/*.nc
Outputs:            data/processed/monthly_observations.csv
                    data/processed/port_environmental_summary.csv
                    data/processed/seasonal_profiles.csv
                    data/processed/t006_run_stats.json

Reproducible execution:
    /tmp/cmvenv/bin/python scripts/t006_process.py
"""
import glob
import json
import math
import os
import time
import warnings
from collections import defaultdict

import numpy as np
import pandas as pd
import xarray as xr

warnings.filterwarnings("ignore")

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PROJ))
MANIFEST = os.path.join(PROJ, "data", "reference", "t005_retrieval_manifest.csv")
PORT_COORDS = os.path.join(PROJ, "data", "reference", "port_coordinates.csv")
OUT = os.path.join(PROJ, "data", "processed")
os.makedirs(OUT, exist_ok=True)

# 60 km captures all manifest-selected coastal platforms (max manifest distance ~55.3 km)
# while rejecting mid-ocean tracks from drifting buoys/ships/cruises (100-10,000+ km away).
MAX_PORT_RADIUS_KM = 60.0
SURFACE_DEPTH_MAX_M = 15.0
DEPTH_NAN_SENTINEL = -9999.0

# Standard variable mapping verified against NetCDF long_name & units attributes.
# Note: LGH4 is "Surface incoming photosynthetic active radiation" [umole/(m2/s)], NOT turbidity.
STD_MAP = {
    "so": "salinity", "PSAL": "salinity", "CNDC": "conductivity",
    "thetao": "temperature", "TEMP": "temperature", "TEMP_DOXY": "temperature",
    "DRYT": "air_temperature", "DEWT": "dew_point",
    "ATMP": "air_pressure", "ATMS": "air_pressure", "ATPT": "air_pressure_tendency",
    "PRES": "sea_water_pressure",
    "o2": "dissolved_oxygen", "DOX1": "dissolved_oxygen",
    "DOX2": "dissolved_oxygen", "DOXY": "dissolved_oxygen",
    "OSAT": "oxygen_saturation",
    "attn": "turbidity_proxy_attn", "kd": "turbidity_proxy_kd",
    "TUR4": "turbidity", "TUR6": "turbidity",
    "LGH4": "par_irradiance", "SINC": "shortwave_radiation",
    "CPHL": "chlorophyll_a", "CHLT": "chlorophyll_a", "CHLA": "chlorophyll_a",
    "FLU2": "fluorescence",
    "PHPH": "ph", "NTAW": "nitrate", "NTRA": "nitrate", "PHOS": "phosphate",
    "SLCA": "silicate", "CDOM": "cdom",
    "EWCT": "current_east", "NSCT": "current_north", "VCSP": "current_speed",
    "VDIR": "current_direction", "HCDT": "current_direction", "HCSP": "current_speed",
    "WSPD": "wind_speed", "WSPE": "wind_speed", "WSPN": "wind_speed",
    "WDIR": "wind_direction", "GSPD": "gust_speed", "GDIR": "gust_direction",
    "RELH": "relative_humidity", "SLEV": "sea_level",
    "VAVH": "wave_height", "VHM0": "wave_height", "VH110": "wave_height",
    "VEMH": "wave_height", "VGHS": "wind_wave_height", "VZMX": "max_wave_height",
    "VTPK": "wave_period", "VTM02": "wave_period", "VTZA": "wave_period",
    "VAVT": "wave_period", "VGTA": "wave_period",
    "VMDR": "wave_direction", "VPED": "wave_direction", "VPSP": "wave_spread",
    "SVEL": "sound_speed",
}
EXCLUDE = {"LATITUDE", "LONGITUDE", "TIME_QC", "POSITION_QC", "DEPTH_QC", "TIME", "DEPTH"}


def clean_float(v):
    try:
        f = float(v)
        return f if np.isfinite(f) else None
    except (TypeError, ValueError):
        return None


# SeaDataNet / EMODnet QC flag convention
#   0 no QC performed  1 good  2 probably good  3 probably bad  4 bad
#   5 value changed (QC'd)  6 below detection limit  7 nominal  8 estimated  9 missing
QC_ACCEPTED = (1.0, 2.0, 5.0, 6.0)
QC_UNASSESSED = (0.0,)          # kept, but counted and labelled on every row


def qc_partition(q_arr, shape):
    """Return (qc_ok_mask, qc_unassessed_mask) for a QC flag array.

    Flags 1, 2, 5, 6 pass; flag 0 is retained but marked unassessed; 3, 4, 7, 8, 9
    and out-of-range integers (e.g. int8 fill -127) are treated as no-QC (pass)
    or rejected respectively.
    """
    if q_arr.shape != shape:
        return np.ones(shape, dtype=bool), np.zeros(shape, dtype=bool)
    q = np.where((q_arr < 0) | (q_arr > 9), np.nan, q_arr)  # integer fill values -> "no QC"
    ok = np.isnan(q) | np.isin(q, QC_ACCEPTED) | np.isin(q, QC_UNASSESSED)
    unassessed = np.isin(q, QC_UNASSESSED) | np.isnan(q)
    return ok, unassessed


# Canonical unit labels for identical quantities reported with different strings
UNIT_NORM = {
    "1e-3": "psu", "0.001": "psu", "psu": "psu", "PSS-78": "psu", "PSU": "psu",
    "degree_Celsius": "degC", "degrees_C": "degC", "degree_celsius": "degC",
    "mmol.m-3": "mmol m-3", "mmol m-3": "mmol m-3", "mmole/m3": "mmol m-3",
    "ntu": "NTU", "NTU": "NTU",
    "hectopascal": "hPa", "hPa": "hPa",
}


def canon_unit(u):
    u = (u or "").strip()
    return UNIT_NORM.get(u, u)


def depth_layer_label(d):
    if d is None or (isinstance(d, float) and np.isnan(d)):
        return "unspecified_depth"
    if float(d) <= SURFACE_DEPTH_MAX_M:
        return "surface_le15m"
    return "subsurface_gt15m"


def haversine_km_vec(lat1, lon1, lat2_deg, lon2_deg):
    """Vectorised great-circle distance (km) from numpy arrays (lat1, lon1) to scalar port."""
    r = 6371.0088
    phi1 = np.radians(lat1)
    phi2 = math.radians(lat2_deg)
    dphi = phi1 - phi2
    dlam = np.radians(lon1 - lon2_deg)
    a = np.sin(dphi * 0.5) ** 2 + np.cos(phi1) * math.cos(phi2) * np.sin(dlam * 0.5) ** 2
    return 2.0 * r * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


def safe_float_array(arr):
    """Convert numeric or byte/string numeric array to float64 with NaN for unparseable values."""
    a = np.asarray(arr)
    if np.issubdtype(a.dtype, np.number):
        return a.astype(np.float64, copy=False)
    # Fallback for bytes/object QC arrays
    flat = pd.to_numeric(pd.Series(a.ravel()).astype(str).str.strip(), errors="coerce").to_numpy(dtype=np.float64)
    return flat.reshape(a.shape)


# ----------------------------------------------------------------------------
# 1. MODELLED channel (CMEMS)
# ----------------------------------------------------------------------------
def process_modelled(man):
    rows, skips, per_var_units = [], [], {}
    sub = man[(man.channel == "modelled") & (man.status.isin(["ok", "already_present"]))]
    for _, r in sub.iterrows():
        fp = os.path.join(ROOT, r["file"])
        if not os.path.exists(fp):
            skips.append({"file": r["file"], "reason": "file missing on disk"})
            continue
        try:
            ds = xr.open_dataset(fp)
            depth_val = float(r.depth_m) if pd.notna(r.depth_m) else 0.0
            dlayer = depth_layer_label(depth_val)
            dist_km = round(float(r.distance_from_port_km), 2)
            # A file can carry several variables ("thetao;so"); iterate all of them
            for var in [v.strip() for v in str(r["variables"]).split(";") if v.strip()]:
                if var not in ds:
                    skips.append({"file": r["file"], "reason": f"variable {var} absent"})
                    continue
                da = ds[var].sel(
                    latitude=float(r.grid_point_lat), longitude=float(r.grid_point_lon),
                    method="nearest")
                da = da.sel(depth=0, method="nearest") if "depth" in da.dims else da
                units = str(ds[var].attrs.get("units", ""))
                per_var_units[var] = units
                lat_pt = round(float(da.latitude), 4) if "latitude" in da.coords else round(float(r.grid_point_lat), 4)
                lon_pt = round(float(da.longitude), 4) if "longitude" in da.coords else round(float(r.grid_point_lon), 4)
                ser = da.squeeze().to_series().dropna()
                for t, v in ser.items():
                    fv = float(v)
                    if not np.isfinite(fv):
                        continue
                    rows.append({
                        "port_id": r.port_id, "port_name": r.port_name,
                        "country": r.country, "channel": "MODELLED",
                        "dataset_id": r.dataset_id, "product_id": r.product_id,
                        "platform_or_point": f"grid:{lat_pt},{lon_pt}",
                        "latitude": lat_pt,
                        "longitude": lon_pt,
                        "distance_from_port_km": dist_km,
                        "depth_m": round(depth_val, 2),
                        "depth_layer": dlayer,
                        "time": pd.Timestamp(t).strftime("%Y-%m"),
                        "variable": var,
                        "standard_variable": STD_MAP.get(var, var),
                        "value": fv, "unit": canon_unit(units), "unit_source": units,
                        "qc_flag": "raw",
                        "value_min": fv, "value_max": fv,
                        "n_valid_raw": 1, "n_total_raw": 1, "n_qc_rejected_raw": 0,
                        "n_qc0_unassessed_raw": 0,
                    })
            ds.close()
        except Exception as e:
            skips.append({"file": r["file"], "reason": f"parse error: {e}"[:200]})
    return pd.DataFrame(rows), skips, per_var_units


# ----------------------------------------------------------------------------
# 2. OBSERVED channel (EMODnet Physics in-situ platforms)
# ----------------------------------------------------------------------------
class _Var:
    """Lightweight stand-in for an xarray DataArray (values, dtype, attrs)."""
    __slots__ = ("values", "dtype", "attrs")

    def __init__(self, values, attrs=None):
        self.values = values
        self.dtype = values.dtype
        self.attrs = attrs or {}


class LazyNc:
    """Lazy h5py reader for EMODnet Physics in-situ NetCDF (HDF5) files.

    Global attributes and 1-D coordinate arrays (TIME, LATITUDE, LONGITUDE) are read
    eagerly; 2-D measurement arrays are read only for the in-radius row subset.
    This avoids decompressing gigabytes of offshore data from moving platforms
    that never approach the target port.
    """

    GEO_KEYS = ("geospatial_lat_min", "geospatial_lat_max",
                "geospatial_lon_min", "geospatial_lon_max")

    def __init__(self, fp):
        import h5py
        self._h5py = h5py
        self._f = h5py.File(fp, "r")
        self.attrs = {}
        for k, v in self._f.attrs.items():
            if isinstance(v, bytes):
                v = v.decode("utf8", "ignore")
            elif isinstance(v, np.ndarray) and v.size == 1:
                v = v.ravel()[0]
            self.attrs[k] = v
        self.datasets = [k for k in self._f.keys() if isinstance(self._f[k], h5py.Dataset)]
        self._coord_cache = {}

    def __contains__(self, k):
        return k in self.datasets

    def _to_float(self, arr, obj):
        fill = obj.attrs.get("_FillValue")
        fv = None
        if fill is not None:
            try:
                fv = float(np.asarray(fill).ravel()[0])
            except Exception:
                fv = None
        arr = np.asarray(arr, dtype=np.float64)
        if fv is not None and np.isfinite(fv):
            arr = np.where(arr == fv, np.nan, arr)
        return arr

    def units(self, name):
        u = self._f[name].attrs.get("units", "")
        return u.decode("utf8", "ignore") if isinstance(u, bytes) else str(u)

    def bbox(self):
        """(lat_min, lat_max, lon_min, lon_max) from global attrs, or None."""
        try:
            return tuple(float(np.asarray(self.attrs[k]).ravel()[0]) for k in self.GEO_KEYS)
        except Exception:
            return None

    def coord(self, name):
        if name not in self._coord_cache:
            if name not in self.datasets:
                return None
            self._coord_cache[name] = self._to_float(self._f[name][()], self._f[name])
        return self._coord_cache[name]

    def read_rows(self, name, rows):
        """Read variable `name` restricted to sorted row indices `rows`
        (or all rows when rows is None). Uses fast contiguous HDF5 slab reads
        instead of slow fancy indexing. Returns float64 with fill -> NaN."""
        obj = self._f[name]
        if rows is None or (len(rows) == obj.shape[0] and rows[0] == 0 and rows[-1] == obj.shape[0] - 1):
            arr = obj[()]
        else:
            i0, i1 = int(rows[0]), int(rows[-1])
            slab = obj[i0:i1 + 1, ...]
            arr = slab if len(rows) == (i1 - i0 + 1) else slab[rows - i0, ...]
        return self._to_float(arr, obj)

    def close(self):
        self._f.close()


def bbox_intersects(bbox, lat_p, lon_p, radius_km):
    """Cheap conservative pre-check: does the file's geospatial bounding box overlap
    the port's radius box (with 5% margin)?"""
    if bbox is None:
        return True
    la0, la1, lo0, lo1 = bbox
    dlat = radius_km / 111.32 * 1.05
    cosl = max(0.2, math.cos(math.radians(lat_p)))
    dlon = radius_km / (111.32 * cosl) * 1.05
    # handle files crossing the antimeridian by simple min/max comparison
    return not (la1 < lat_p - dlat or la0 > lat_p + dlat or lo1 < lon_p - dlon or lo0 > lon_p + dlon)


def _process_one_platform(args):
    """Worker: aggregate all .nc files for a single EMODnet platform across its target port(s)."""
    code, key, nc_files, port_list = args
    acc = {pm["port_id"]: {} for pm in port_list}
    raw_tot = {pm["port_id"]: defaultdict(lambda: [0, 0, 0]) for pm in port_list}  # cells, rejected, unassessed
    var_unit = {}
    observed_units = defaultdict(set)
    plat_name = code
    plat_type = ""
    p_in = {pm["port_id"]: 0 for pm in port_list}
    p_out = {pm["port_id"]: 0 for pm in port_list}
    p_files_ok = 0
    p_bbox_skip = 0
    n_files_parsed = 0
    total_qc_rej = 0
    total_un = 0
    skips = []
    _pt0 = time.time()

    for fp in nc_files:
        try:
            nc = LazyNc(fp)
        except Exception as e:
            skips.append({"file": os.path.relpath(fp, ROOT), "reason": f"open error: {e}"[:200]})
            continue
        n_files_parsed += 1
        try:
            if plat_name == code and nc.attrs.get("platformName"):
                plat_name = str(nc.attrs.get("platformName"))
            if not plat_type and nc.attrs.get("platformType_description"):
                plat_type = str(nc.attrs.get("platformType_description"))

            t_var = "TIME" if "TIME" in nc else ("time" if "time" in nc else None)
            if t_var is None:
                skips.append({"file": os.path.relpath(fp, ROOT), "reason": "missing TIME"})
                continue
            tsec = nc.coord(t_var)
            if tsec is None or tsec.size == 0:
                skips.append({"file": os.path.relpath(fp, ROOT), "reason": "empty TIME"})
                continue
            t_valid = np.isfinite(tsec)
            if not t_valid.any():
                skips.append({"file": os.path.relpath(fp, ROOT), "reason": "all TIME NaN"})
                continue
            t = pd.to_datetime(np.where(t_valid, tsec, 0.0), unit="s", errors="coerce")
            t_valid &= ~pd.isna(t)
            n_t = int(len(tsec))
            ym_1d = (np.nan_to_num(t.year.to_numpy(dtype=np.float64), nan=0.0).astype(np.int32) * 100
                     + np.nan_to_num(t.month.to_numpy(dtype=np.float64), nan=0.0).astype(np.int32))

            bbox = nc.bbox()
            port_rows = {}
            for pm in port_list:
                pid = pm["port_id"]
                if bbox is not None and not bbox_intersects(bbox, pm["port_lat"], pm["port_lon"], MAX_PORT_RADIUS_KM):
                    p_bbox_skip += 1
                    port_rows[pid] = None
                    continue
                lat_1d = nc.coord("LATITUDE")
                lon_1d = nc.coord("LONGITUDE")
                attr_lat = clean_float(nc.attrs.get("latitude"))
                attr_lon = clean_float(nc.attrs.get("longitude"))
                if lat_1d is None or lon_1d is None:
                    lat_1d = np.full(n_t, attr_lat if attr_lat is not None else np.nan)
                    lon_1d = np.full(n_t, attr_lon if attr_lon is not None else np.nan)
                else:
                    lat_1d = lat_1d.ravel()
                    lon_1d = lon_1d.ravel()
                    if len(lat_1d) != n_t or len(lon_1d) != n_t:
                        lat_1d = np.full(n_t, float(np.nanmean(lat_1d)) if np.isfinite(lat_1d).any() else (attr_lat or np.nan))
                        lon_1d = np.full(n_t, float(np.nanmean(lon_1d)) if np.isfinite(lon_1d).any() else (attr_lon or np.nan))
                    elif attr_lat is not None:
                        lat_1d = np.where(np.isfinite(lat_1d), lat_1d, attr_lat)
                        lon_1d = np.where(np.isfinite(lon_1d), lon_1d, attr_lon)
                coord_ok = np.isfinite(lat_1d) & np.isfinite(lon_1d)
                if coord_ok.any():
                    dist_1d = np.full(n_t, np.nan)
                    dist_1d[coord_ok] = haversine_km_vec(lat_1d[coord_ok], lon_1d[coord_ok], pm["port_lat"], pm["port_lon"])
                    in_rad = t_valid & coord_ok & (dist_1d <= MAX_PORT_RADIUS_KM)
                    out_rad = (t_valid & coord_ok & ~np.isfinite(dist_1d)) | (t_valid & coord_ok & (dist_1d > MAX_PORT_RADIUS_KM))
                else:
                    md = pm["manifest_dist_km"]
                    dist_1d = np.full(n_t, md if md is not None else np.nan)
                    in_rad = t_valid & np.array([md is not None and md <= MAX_PORT_RADIUS_KM] * n_t)
                    out_rad = np.zeros(n_t, dtype=bool)
                p_in[pid] += int(in_rad.sum())
                p_out[pid] += int(out_rad.sum())
                port_rows[pid] = (np.where(in_rad)[0], dist_1d, lat_1d, lon_1d) if in_rad.any() else None

            active = {pid: v for pid, v in port_rows.items() if v is not None}
            if not active:
                p_files_ok += 1
                continue

            # Cache full-file reads when multiple ports (e.g. OBSEA -> ES-BCN + ES-TAR) use identical row slice
            def _row_sig(rows):
                if len(rows) == n_t and rows[0] == 0 and rows[-1] == n_t - 1:
                    return ("ALL",)
                return (int(rows[0]), int(rows[-1]), int(len(rows)))

            # Depth read once per distinct row signature
            dep_cache = {}
            dep_key = "_nc4_non_coord_DEPTH" if "_nc4_non_coord_DEPTH" in nc else ("DEPTH" if "DEPTH" in nc else None)
            if dep_key is not None:
                d_obj = nc._f[dep_key]
                for pid, (rows, _, _, _) in active.items():
                    sig = _row_sig(rows)
                    if sig in dep_cache:
                        continue
                    if d_obj.ndim >= 1 and d_obj.shape[0] == n_t:
                        dr = nc.read_rows(dep_key, rows)
                        dep_cache[sig] = dr.reshape(-1, 1) if dr.ndim == 1 else dr
                    elif d_obj.ndim == 1 and d_obj.shape[0] > 0 and dep_key == "DEPTH":
                        dr = nc._to_float(d_obj[()], d_obj)
                        dep_cache[sig] = (np.broadcast_to(dr.reshape(1, -1), (len(rows), len(dr)))
                                          if (np.isfinite(dr).any() and not np.all(dr == 0.0)) else None)
                    else:
                        dep_cache[sig] = None

            for var in nc.datasets:
                if var.startswith("_nc4_") or var in EXCLUDE or var in ("TIME", "time", "LATITUDE", "LONGITUDE", "DEPTH") or var.endswith(("_QC", "_DM")):
                    continue
                obj = nc._f[var]
                if obj.dtype.kind not in "fiu":
                    continue
                if obj.ndim not in (1, 2) or obj.shape[0] != n_t or any(d == 0 for d in obj.shape):
                    continue
                unit_str = nc.units(var)
                var_unit[var] = unit_str
                observed_units[var].add(unit_str)

                qname = var + "_QC"
                q_obj = nc._f[qname] if qname in nc.datasets else None
                q_valid_shape = (q_obj is not None and q_obj.dtype.kind in "fiu"
                                 and q_obj.ndim == obj.ndim and q_obj.shape == obj.shape)

                val_cache, qc_cache = {}, {}
                for pid, (rows, dist_1d, lat_1d, lon_1d) in active.items():
                    sig = _row_sig(rows)
                    if sig not in val_cache:
                        v_arr = nc.read_rows(var, rows)
                        val_cache[sig] = v_arr.reshape(-1, 1) if v_arr.ndim == 1 else v_arr
                    vals = val_cache[sig]
                    if vals.shape[0] != len(rows):
                        continue
                    shape = vals.shape

                    dep_raw = dep_cache.get(sig)
                    if dep_raw is not None and dep_raw.shape == shape:
                        dep = dep_raw
                    elif dep_raw is not None and dep_raw.shape[0] == shape[0] and dep_raw.shape[1] == 1:
                        dep = np.broadcast_to(dep_raw, shape)
                    elif dep_raw is not None and dep_raw.shape[0] == shape[0] and shape[1] == 1:
                        dep = dep_raw[:, :1]
                    else:
                        dep = np.full(shape, np.nan)

                    if q_valid_shape:
                        if sig not in qc_cache:
                            q_arr = nc.read_rows(qname, rows)
                            q_arr = q_arr.reshape(-1, 1) if q_arr.ndim == 1 else q_arr
                            qc_cache[sig] = qc_partition(q_arr, shape)
                        qc_ok, qc_unassessed = qc_cache[sig]
                    else:
                        qc_ok = np.ones(shape, dtype=bool)
                        qc_unassessed = np.zeros(shape, dtype=bool)

                    # Denormalised doubles (|v| < 1e-30 and v != 0) are bit-pattern artefacts, not measurements
                    denormal = (vals != 0.0) & (np.abs(vals) < 1e-30)
                    finite_val = np.isfinite(vals) & (np.abs(vals) < 1e20) & ~denormal
                    good_val = finite_val & qc_ok
                    n_rej = int((finite_val & ~qc_ok).sum()) + int(denormal.sum())
                    n_un = int((good_val & qc_unassessed).sum())
                    rt = raw_tot[pid][var]
                    rt[0] += int(vals.size)
                    rt[1] += n_rej
                    rt[2] += n_un
                    total_qc_rej += n_rej
                    total_un += n_un
                    if not good_val.any():
                        continue

                    g_val = vals[good_val]
                    g_un = qc_unassessed[good_val]
                    g_ym = np.broadcast_to(ym_1d[rows].reshape(-1, 1), shape)[good_val]
                    g_dep_raw = dep[good_val]
                    # 1-metre depth bins prevent continuous gliders/profilers from exploding into 0.1m slices
                    g_dep = np.where(np.isfinite(g_dep_raw), np.round(g_dep_raw, 0), DEPTH_NAN_SENTINEL)
                    g_lat = np.broadcast_to(lat_1d[rows].reshape(-1, 1), shape)[good_val]
                    g_lon = np.broadcast_to(lon_1d[rows].reshape(-1, 1), shape)[good_val]
                    g_dist = np.broadcast_to(dist_1d[rows].reshape(-1, 1), shape)[good_val]

                    dfv = pd.DataFrame({"ym": g_ym.astype(np.int64), "dep": g_dep, "val": g_val,
                                        "lat": g_lat, "lon": g_lon, "dist": g_dist, "un": g_un})
                    grp = dfv.groupby(["ym", "dep"], sort=False).agg(
                        v_sum=("val", "sum"), v_cnt=("val", "count"),
                        v_min=("val", "min"), v_max=("val", "max"),
                        lat_sum=("lat", "sum"), lon_sum=("lon", "sum"),
                        dist_sum=("dist", "sum"), un_sum=("un", "sum"))
                    p_acc = acc[pid]
                    for (ym_k, dep_k), row in grp.iterrows():
                        k = (var, int(ym_k), float(dep_k))
                        cur = p_acc.get(k)
                        if cur is None:
                            p_acc[k] = [float(row.v_sum), int(row.v_cnt), float(row.v_min), float(row.v_max),
                                        float(row.lat_sum), float(row.lon_sum), float(row.dist_sum),
                                        int(row.un_sum)]
                        else:
                            cur[0] += float(row.v_sum)
                            cur[1] += int(row.v_cnt)
                            if float(row.v_min) < cur[2]:
                                cur[2] = float(row.v_min)
                            if float(row.v_max) > cur[3]:
                                cur[3] = float(row.v_max)
                            cur[4] += float(row.lat_sum)
                            cur[5] += float(row.lon_sum)
                            cur[6] += float(row.dist_sum)
                            cur[7] += int(row.un_sum)
            p_files_ok += 1
        except Exception as e:
            skips.append({"file": os.path.relpath(fp, ROOT), "reason": f"agg error: {e}"[:200]})
        finally:
            nc.close()

    out_rows = []
    plat_stats = {}
    cnt_by = {pid: defaultdict(int) for pid in acc}
    for pid, p_acc in acc.items():
        for (var, _, _), cur in p_acc.items():
            cnt_by[pid][var] += cur[1]

    for pm in port_list:
        pid = pm["port_id"]
        p_acc = acc[pid]
        plat_stats[f"{pid}:{code}"] = {
            "port_id": pid, "platform": code, "platform_name": plat_name,
            "platform_type": plat_type, "files_ok": p_files_ok,
            "files_bbox_skipped": p_bbox_skip,
            "timesteps_in_radius": p_in[pid], "timesteps_out_of_radius": p_out[pid],
            "monthly_rows_emitted": len(p_acc),
        }
        for (var, ym_k, dep_k), cur in p_acc.items():
            v_sum, v_cnt, v_min, v_max, lat_sum, lon_sum, dist_sum, un_sum = cur
            dep_val = np.nan if dep_k == DEPTH_NAN_SENTINEL else dep_k
            tot_cells, tot_rej, tot_un = raw_tot[pid][var]
            share = (v_cnt / cnt_by[pid][var]) if cnt_by[pid][var] else 0.0
            mean_lat = round(lat_sum / v_cnt, 4) if np.isfinite(lat_sum) else None
            mean_lon = round(lon_sum / v_cnt, 4) if np.isfinite(lon_sum) else None
            mean_dist = round(dist_sum / v_cnt, 2) if np.isfinite(dist_sum) else pm["manifest_dist_km"]
            u_raw = var_unit.get(var, "")
            qc_str = f"monthly_agg_n={v_cnt}"
            if un_sum:
                qc_str += f";qc0_unassessed={int(un_sum)}"
            out_rows.append({
                "port_id": pid, "port_name": pm["port_name"], "country": pm["country"],
                "channel": "OBSERVED", "dataset_id": key, "product_id": "EMODnet Physics ERDDAP",
                "platform_or_point": f"{code} ({plat_name})",
                "latitude": mean_lat, "longitude": mean_lon, "distance_from_port_km": mean_dist,
                "depth_m": dep_val, "depth_layer": depth_layer_label(dep_val),
                "time": f"{ym_k // 100:04d}-{ym_k % 100:02d}",
                "variable": var, "standard_variable": STD_MAP.get(var, var),
                "value": v_sum / v_cnt, "unit": canon_unit(u_raw), "unit_source": u_raw,
                "qc_flag": qc_str,
                "value_min": v_min, "value_max": v_max,
                "n_valid_raw": v_cnt,
                "n_total_raw": int(round(tot_cells * share)),
                "n_qc_rejected_raw": int(round(tot_rej * share)),
                "n_qc0_unassessed_raw": int(round(tot_un * share)),
            })

    return {
        "code": code,
        "elapsed": round(time.time() - _pt0, 1),
        "rows": out_rows,
        "skips": skips,
        "n_files_parsed": n_files_parsed,
        "p_files_ok": p_files_ok,
        "p_bbox_skip": p_bbox_skip,
        "in_rad": sum(p_in.values()),
        "out_rad": sum(p_out.values()),
        "qc_rej": total_qc_rej,
        "qc_unassessed": total_un,
        "observed_units": {k: sorted(v) for k, v in observed_units.items()},
        "plat_stats": plat_stats,
    }


def process_observed(man, port_coords_map):
    """Parallel per-platform processing of all EMODnet in-situ NetCDF files."""
    from concurrent.futures import ProcessPoolExecutor, as_completed

    skips = []
    ok = man[(man.channel == "observed") & (man.status.isin(["ok", "already_present"]))]

    plat_ports = defaultdict(list)
    seen_pairs = set()
    for _, r in ok.iterrows():
        ds_id = str(r["dataset_id"])
        pair = (ds_id, r["port_id"])
        if pair in seen_pairs:
            continue
        seen_pairs.add(pair)
        if r["port_id"] in port_coords_map:
            plat, plon = port_coords_map[r["port_id"]]
        else:
            plat, plon = float(r["latitude"]), float(r["longitude"])
        plat_ports[ds_id].append({
            "port_id": r["port_id"], "port_name": r["port_name"], "country": r["country"],
            "port_lat": plat, "port_lon": plon,
            "manifest_dist_km": clean_float(r["distance_from_port_km"]),
        })

    jobs = []
    for plat_dir in sorted(glob.glob(os.path.join(PROJ, "data", "raw", "t005", "emodnet", "*"))):
        if not os.path.isdir(plat_dir):
            continue
        code = os.path.basename(plat_dir)
        nc_files = sorted(glob.glob(os.path.join(plat_dir, "*.nc")))
        if not nc_files:
            continue
        key = code if code in plat_ports else (f"platform:{code}" if f"platform:{code}" in plat_ports else code)
        port_list = plat_ports.get(key)
        if not port_list:
            st = man[man.dataset_id == key]
            status = st.status.iloc[0] if len(st) else "not_in_manifest"
            skips.append({"platform": code, "n_files": len(nc_files), "reason": f"manifest status={status}"})
            continue
        jobs.append((code, key, nc_files, port_list))

    # Schedule largest platforms first for balanced parallel tail latency
    jobs.sort(key=lambda j: -sum(os.path.getsize(f) for f in j[2]))

    out_rows = []
    n_files_parsed = 0
    n_files_bbox_skipped = 0
    platform_spatial_stats = {}
    observed_units = defaultdict(set)
    total_raw_in_radius = 0
    total_raw_out_of_radius = 0
    total_raw_qc_rejected = 0
    total_raw_qc_unassessed = 0

    max_workers = min(6, max(1, os.cpu_count() or 4))
    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        futs = {ex.submit(_process_one_platform, j): j[0] for j in jobs}
        for fut in as_completed(futs):
            res = fut.result()
            out_rows.extend(res["rows"])
            skips.extend(res["skips"])
            n_files_parsed += res["n_files_parsed"]
            n_files_bbox_skipped += res["p_bbox_skip"]
            total_raw_in_radius += res["in_rad"]
            total_raw_out_of_radius += res["out_rad"]
            total_raw_qc_rejected += res["qc_rej"]
            total_raw_qc_unassessed += res["qc_unassessed"]
            for k, ulist in res["observed_units"].items():
                observed_units[k].update(ulist)
            platform_spatial_stats.update(res["plat_stats"])
            print(f"  done {res['code']:20s}: ok_files={res['p_files_ok']:3d} bbox_skip={res['p_bbox_skip']:2d} "
                  f"rows={len(res['rows']):5d} skips={len(res['skips'])} ({res['elapsed']}s)", flush=True)

    obs_cols = [
        "port_id", "port_name", "country", "channel", "dataset_id", "product_id",
        "platform_or_point", "latitude", "longitude", "distance_from_port_km",
        "depth_m", "depth_layer", "time", "variable", "standard_variable", "value",
        "unit", "unit_source", "qc_flag", "value_min", "value_max", "n_valid_raw",
        "n_total_raw", "n_qc_rejected_raw", "n_qc0_unassessed_raw",
    ]
    obs_df = pd.DataFrame(out_rows) if out_rows else pd.DataFrame(columns=obs_cols)
    meta_stats = {
        "n_files_parsed": n_files_parsed,
        "n_files_bbox_skipped": n_files_bbox_skipped,
        "total_timesteps_in_radius": total_raw_in_radius,
        "total_timesteps_out_of_radius": total_raw_out_of_radius,
        "total_raw_qc_rejected": total_raw_qc_rejected,
        "total_raw_qc_unassessed": total_raw_qc_unassessed,
        "observed_units": {k: sorted(v) for k, v in sorted(observed_units.items())},
        "platform_spatial_stats": dict(sorted(platform_spatial_stats.items())),
    }
    return obs_df, skips, meta_stats


# ----------------------------------------------------------------------------
# 3. Anomaly flagging (3x IQR within channel x standard_variable x unit)
# ----------------------------------------------------------------------------
# Hard oceanographic physical bounds (flagged as physical_bound_exceeded, never deleted)
PHYSICAL_BOUNDS = {
    ("salinity", "psu"): (0.0, 45.0),
    ("temperature", "degC"): (-2.5, 40.0),
    ("turbidity", "NTU"): (0.0, 4000.0),
    ("ph", "1"): (5.0, 10.0),
    ("dissolved_oxygen", "mmol m-3"): (0.0, 800.0),
    ("dissolved_oxygen", "ml/l"): (0.0, 18.0),
    ("dissolved_oxygen", "umole/kg"): (0.0, 800.0),
}


def flag_anomalies(df):
    flags = pd.Series("ok", index=df.index, dtype="object")
    per_group_outliers = {}
    n_phys = 0

    # Stage A: Physical bounds (applies regardless of sample count, e.g. n < 8)
    for (sv, unit), (plo, phi) in PHYSICAL_BOUNDS.items():
        mask = (df["standard_variable"] == sv) & (df["unit"] == unit) & ((df["value"] < plo) | (df["value"] > phi))
        if mask.any():
            flags.loc[df.index[mask]] = "physical_bound_exceeded"
            n_phys += int(mask.sum())

    # Stage B: Statistical 3x IQR within each channel x port x standard_variable x unit x depth_layer
    key_cols = ["channel", "port_id", "standard_variable", "unit", "depth_layer"]
    for (ch, pid, sv, unit, dl), g in df.groupby(key_cols, dropna=False):
        v = g["value"]
        # Exclude already-flagged physical impossibilities from IQR fence estimation
        ok_base = flags.loc[g.index] == "ok"
        v_ok = v[ok_base]
        if len(v_ok) >= 8:
            q1, q3 = float(v_ok.quantile(0.25)), float(v_ok.quantile(0.75))
            iqr = q3 - q1
            if iqr > 0:
                lo, hi = q1 - 3.0 * iqr, q3 + 3.0 * iqr
                out_iqr = ok_base & ((v < lo) | (v > hi))
                if out_iqr.any():
                    flags.loc[g.index[out_iqr]] = "outlier_iqr3"

        flagged = flags.loc[g.index] != "ok"
        cnt = int(flagged.sum())
        if cnt > 0:
            mean_all = float(v.mean())
            mean_clean = float(v[~flagged].mean()) if (~flagged).any() else float("nan")
            per_group_outliers[f"{ch}|{pid}|{sv}|{unit}|{dl}"] = {
                "n_total": int(len(v)),
                "n_outliers": cnt,
                "n_physical": int((flags.loc[g.index] == "physical_bound_exceeded").sum()),
                "n_iqr3": int((flags.loc[g.index] == "outlier_iqr3").sum()),
                "pct_outliers": round(100.0 * cnt / len(v), 2),
                "mean_with_outliers": round(mean_all, 4),
                "mean_without_outliers": round(mean_clean, 4) if np.isfinite(mean_clean) else None,
                "mean_delta": round(mean_all - mean_clean, 4) if np.isfinite(mean_clean) else None,
            }
    df["anomaly_flag"] = flags
    n_flag = int((flags != "ok").sum())
    return df, n_flag, per_group_outliers


def main():
    t0 = time.time()
    man = pd.read_csv(MANIFEST)
    man["dataset_id"] = man["dataset_id"].astype(str)

    pcoords_df = pd.read_csv(PORT_COORDS)
    port_coords_map = {
        r["port_id"]: (float(r["latitude"]), float(r["longitude"]))
        for _, r in pcoords_df.iterrows()
    }

    mod, mod_skips, units_mod = process_modelled(man)
    print(f"modelled done: {len(mod)} rows, {len(mod_skips)} skips ({time.time()-t0:.1f}s)", flush=True)

    t1 = time.time()
    obs, obs_skips, obs_meta = process_observed(man, port_coords_map)
    print(
        f"observed done: {len(obs)} rows, {obs_meta['n_files_parsed']} files, "
        f"{len(obs_skips)} skips, {obs_meta['total_timesteps_out_of_radius']} out-of-radius timesteps filtered "
        f"({time.time()-t1:.1f}s)",
        flush=True,
    )

    obs = obs[~obs.standard_variable.isna()].copy()
    mod = mod[~mod.standard_variable.isna()].copy()
    df = pd.concat([mod, obs], ignore_index=True)

    df, n_flag, outlier_impact = flag_anomalies(df)
    df["time"] = pd.to_datetime(df["time"])
    df["month"] = df["time"].dt.month
    df["season"] = df["month"].map({
        12: "DJF", 1: "DJF", 2: "DJF",
        3: "MAM", 4: "MAM", 5: "MAM",
        6: "JJA", 7: "JJA", 8: "JJA",
        9: "SON", 10: "SON", 11: "SON",
    })
    df["qc_flag"] = df["qc_flag"].astype(str)

    ok_qc = df[df.qc_flag.str.startswith(("raw", "good", "monthly_agg"))].copy()

    # 1. monthly_observations.csv
    out_m = df.sort_values(["channel", "port_id", "standard_variable", "depth_layer", "time"])
    out_m.to_csv(os.path.join(OUT, "monthly_observations.csv"), index=False)

    # 2. port_environmental_summary.csv (port x channel x depth_layer x standard_variable x unit)
    grp_cols = ["port_id", "port_name", "country", "channel", "depth_layer", "standard_variable", "unit"]
    g = ok_qc.groupby(grp_cols, dropna=False)
    summ = g.agg(
        n_obs=("value", "size"),
        n_raw_samples=("n_valid_raw", "sum"),
        value_mean=("value", "mean"),
        value_median=("value", "median"),
        value_p05=("value", lambda s: float(s.quantile(0.05))),
        value_p95=("value", lambda s: float(s.quantile(0.95))),
        value_min=("value", "min"),
        value_max=("value", "max"),
        value_std=("value", "std"),
        depth_min_m=("depth_m", "min"),
        depth_max_m=("depth_m", "max"),
        distance_mean_km=("distance_from_port_km", "mean"),
        time_start=("time", "min"),
        time_end=("time", "max"),
        n_outliers=("anomaly_flag", lambda s: int((s != "ok").sum())),
        n_qc_rejected_raw=("n_qc_rejected_raw", "sum"),
        n_qc0_unassessed_raw=("n_qc0_unassessed_raw", "sum"),
    ).reset_index()

    # Add mean excluding outliers to quantify anomaly impact per summary row
    clean_means = (
        ok_qc[ok_qc.anomaly_flag == "ok"]
        .groupby(grp_cols, dropna=False)["value"]
        .mean()
        .rename("value_mean_excl_outliers")
        .reset_index()
    )
    summ = summ.merge(clean_means, on=grp_cols, how="left")
    summ["distance_mean_km"] = summ["distance_mean_km"].round(2)
    summ.to_csv(os.path.join(OUT, "port_environmental_summary.csv"), index=False)

    # 3. seasonal_profiles.csv
    seas_cols = grp_cols + ["season"]
    seas = ok_qc.groupby(seas_cols, dropna=False).agg(
        n_obs=("value", "size"),
        n_raw_samples=("n_valid_raw", "sum"),
        value_mean=("value", "mean"),
        value_median=("value", "median"),
        value_p05=("value", lambda s: float(s.quantile(0.05))),
        value_p95=("value", lambda s: float(s.quantile(0.95))),
        value_std=("value", "std"),
        value_min=("value", "min"),
        value_max=("value", "max"),
    ).reset_index()
    seas.to_csv(os.path.join(OUT, "seasonal_profiles.csv"), index=False)

    # 4. Run stats JSON
    stats = {
        "generated_utc": pd.Timestamp.utcnow().isoformat(),
        "elapsed_seconds": round(time.time() - t0, 1),
        "spatial_filter_radius_km": MAX_PORT_RADIUS_KM,
        "qc_policy": {
            "accepted_flags": list(QC_ACCEPTED),
            "kept_but_labelled_flags": list(QC_UNASSESSED),
            "rejected_flags": "3, 4, 7, 8, 9",
            "denormal_guard": "|v| < 1e-30 and v != 0 treated as invalid artefact",
            "anomaly_rule": "3 x IQR within channel x port x standard_variable x unit x depth_layer; flagged, never removed",
        },
        "surface_depth_cutoff_m": SURFACE_DEPTH_MAX_M,
        "n_modelled_rows": int(len(mod)),
        "n_observed_rows": int(len(obs)),
        "n_total_rows": int(len(df)),
        "n_modelled_ports": int(mod.port_id.nunique()),
        "n_observed_ports": int(obs.port_id.nunique()) if len(obs) else 0,
        "n_observed_platforms": int(obs.dataset_id.nunique()) if len(obs) else 0,
        "n_observed_files_parsed": obs_meta["n_files_parsed"],
        "n_observed_files_bbox_skipped": obs_meta["n_files_bbox_skipped"],
        "observed_timesteps_in_radius": obs_meta["total_timesteps_in_radius"],
        "observed_timesteps_out_of_radius": obs_meta["total_timesteps_out_of_radius"],
        "observed_raw_qc_rejected": obs_meta["total_raw_qc_rejected"],
        "observed_raw_qc0_unassessed_kept": obs_meta["total_raw_qc_unassessed"],
        "n_modelled_skips": len(mod_skips),
        "n_observed_skips": len(obs_skips),
        "modelled_skips": mod_skips,
        "observed_skips": obs_skips[:200],
        "manifest": {
            "rows": int(len(man)),
            "status_counts": man.status.value_counts().to_dict(),
            "channel_counts": man.channel.value_counts().to_dict(),
        },
        "std_variables": {
            c: sorted(df[df.channel == c].standard_variable.unique().tolist())
            for c in sorted(df.channel.unique())
        },
        "depth_layers": {
            c: df[df.channel == c].depth_layer.value_counts().to_dict()
            for c in sorted(df.channel.unique())
        },
        "n_outliers_flagged": int(n_flag),
        "outlier_impact_by_group": outlier_impact,
        "modelled_units": units_mod,
        "observed_units": obs_meta["observed_units"],
        "platform_spatial_stats": obs_meta["platform_spatial_stats"],
        "time_ranges": {
            c: {"start": str(df[df.channel == c].time.min()), "end": str(df[df.channel == c].time.max())}
            for c in sorted(df.channel.unique())
        },
        "outputs": {
            "monthly_observations_rows": int(len(out_m)),
            "monthly_observations_mb": round(os.path.getsize(os.path.join(OUT, "monthly_observations.csv")) / 1e6, 2),
            "port_environmental_summary_rows": int(len(summ)),
            "seasonal_profiles_rows": int(len(seas)),
        },
    }
    with open(os.path.join(OUT, "t006_run_stats.json"), "w") as f:
        json.dump(stats, f, indent=2, default=str)

    compact = {k: v for k, v in stats.items()
               if k not in ("modelled_skips", "observed_skips", "platform_spatial_stats", "outlier_impact_by_group")}
    print(json.dumps(compact, indent=2, default=str))


if __name__ == "__main__":
    main()
