#!/usr/bin/env python3
"""
T-002 step: derive the per-port / per-parameter availability verdicts from the
committed probe outputs and emit the matrix used in
`documentation/data-availability-report.md`.

Inputs (committed raw data, no network access):
  projects/european_port_atlas/data/raw/t002/emodnet_platform_probe.csv
      EMODnet Physics in-situ platform coverage within 50 km of each port.
  projects/european_port_atlas/data/raw/t002/copernicus_model_probe.csv
      Copernicus Marine model-grid coverage near each port.
  projects/european_port_atlas/data/reference/port_coordinates.csv

Outputs:
  projects/european_port_atlas/data/raw/t002/availability_verdicts.csv
      (one row per port x parameter, with the evidence that produced the verdict)

Verdict rules (applied identically to every port and parameter)
-----------------------------------------------------------------
A verdict of "sufficient" / "partial" / "none" is derived only from the two
probe tables above. Observed (EMODnet in-situ) and modelled (Copernicus
Marine) evidence are scored separately and never merged into a single
"measurement" statement.

  sufficient
      An OBSERVED platform within 50 km of the port reports the parameter and
      its record is long enough to support monthly means and seasonality
      (>= 10 years continuous, or >= 5 years and still active), AND a model
      grid point lies within 25 km so that gaps can be filled with clearly
      labelled modelled values.

  partial
      Any one of:
        * observed platform within 50 km but the record is short, intermittent,
          or historic-only (series already ended);
        * observed platform within 50 km but no model grid point within 25 km
          (no gap-filling source close enough to the port);
        * NO observed platform within 50 km, but a model grid point exists
          (model-only coverage - usable, but it is not an in-port
          measurement).

  none
      No observed platform within 50 km AND no model grid point for that
      parameter (either the regional product does not publish the variable,
      or every candidate cell is masked/outside the domain).

"Active" means the last observation is within 5 years of the retrieval date.
Where the EMODnet platform metadata does not publish a first-observation date
the record length is reported as "start not published" and the verdict is
capped at "partial" unless a model grid point is also within 25 km.

Usage:
    python3 t002_derive_verdicts.py \
        --probe-dir projects/european_port_atlas/data/raw/t002 \
        --port-csv projects/european_port_atlas/data/reference/port_coordinates.csv \
        --out-csv  projects/european_port_atlas/data/raw/t002/availability_verdicts.csv
"""

from __future__ import annotations

import argparse
import csv
import datetime
import os
import sys

RETRIEVAL_DATE = datetime.date(2026, 12, 11)
OBS_RADIUS_KM = 50.0     # radius searched for observed platforms (probe setting)
MODEL_NEAR_KM = 25.0     # model grid point considered "at the port"
LONG_RECORD_YEARS = 10.0 # continuous record needed for monthly climatology
ACTIVE_RECORD_YEARS = 5.0
ACTIVE_WINDOW_YEARS = 5.0

# parameter key -> (label, model column, model product description)
PARAMETERS = [
    ("sal", "Salinity", "model_sal_grid_distance_km",
     "Copernicus Marine regional reanalysis, surface salinity (so), monthly means"),
    ("temp", "Water temperature", "model_temp_grid_distance_km",
     "Copernicus Marine regional reanalysis, surface potential temperature (thetao), monthly means"),
    ("turb", "Turbidity", "bgc_kd_grid_distance_km",
     "Copernicus Marine regional BGC reanalysis, light attenuation (attn / kd), monthly means "
     "- turbidity PROXY, not a turbidity measurement"),
    ("dox", "Dissolved oxygen", "bgc_o2_grid_distance_km",
     "Copernicus Marine regional BGC reanalysis, dissolved oxygen (o2), monthly means"),
]


def parse_date(value: str):
    value = (value or "").strip()
    if not value:
        return None
    try:
        return datetime.datetime.strptime(value[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def as_float(value: str):
    value = (value or "").strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def load(path: str) -> dict:
    with open(path, newline="", encoding="utf-8") as fh:
        return {row["port_id"]: row for row in csv.DictReader(fh)}


def classify(obs_distance, first_obs, last_obs, model_distance):
    """Return (verdict, evidence text) for one port x parameter."""
    obs_d = as_float(obs_distance)
    model_d = as_float(model_distance)
    first = parse_date(first_obs)
    last = parse_date(last_obs)

    if obs_d is None:
        if model_d is None:
            return "none", ("no observed platform within %.0f km and no usable model grid point "
                            "for this parameter" % OBS_RADIUS_KM)
        if model_d <= MODEL_NEAR_KM:
            return "partial", ("no observed platform within %.0f km; model-only coverage, nearest "
                               "wet model grid point %.1f km from the port" % (OBS_RADIUS_KM, model_d))
        return "partial", ("no observed platform within %.0f km; nearest wet model grid point "
                           "%.1f km from the port" % (OBS_RADIUS_KM, model_d))

    if last is None:
        return "partial", ("observed platform within %.1f km but the platform metadata publishes no "
                           "observation dates" % obs_d)

    years = (last - first).days / 365.25 if first else None
    active = (RETRIEVAL_DATE - last).days / 365.25 <= ACTIVE_WINDOW_YEARS
    long_enough = years is not None and years >= LONG_RECORD_YEARS
    active_enough = active and years is not None and years >= ACTIVE_RECORD_YEARS
    model_near = model_d is not None and model_d <= MODEL_NEAR_KM

    if long_enough or active_enough:
        if model_near:
            span = ("%.1f yr continuous record" % years) if years is not None else \
                   "record of unstated length (start date not published)"
            tail = ", series still active" if active else ", series ended %s" % last
            return "sufficient", ("observed platform within %.1f km with %s%s; model grid point "
                                  "%.1f km from the port available for gap filling"
                                  % (obs_d, span, tail, model_d))
        return "partial", ("observed platform within %.1f km with %s%s, but no model grid point "
                           "within %.0f km to fill gaps"
                           % (obs_d, ("%.1f yr continuous record" % years) if years is not None
                              else "record of unstated length (start date not published)",
                              ", series still active" if active else ", series ended %s" % last,
                              MODEL_NEAR_KM))

    if years is None:
        return "partial", ("observed platform within %.1f km, record start not published in the "
                           "platform metadata, last observation %s" % (obs_d, last))
    if active:
        return "partial", ("observed platform within %.1f km, series active to %s but the record is "
                           "only %.1f yr long - too short for a monthly climatology"
                           % (obs_d, last, years))
    return "partial", ("observed platform within %.1f km, record %.1f yr ending %s (series no longer "
                       "active)" % (obs_d, years, last))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--port-csv", required=True)
    ap.add_argument("--out-csv", required=True)
    args = ap.parse_args()

    obs = load(os.path.join(args.probe_dir, "emodnet_platform_probe.csv"))
    mod = load(os.path.join(args.probe_dir, "copernicus_model_probe.csv"))
    ports = load(args.port_csv)

    fields = ["port_id", "port_name", "country", "parameter", "verdict",
              "observed_platform", "observed_distance_km", "observed_first_obs",
              "observed_last_obs", "observed_record_years", "observed_active",
              "model_product_id", "model_variable", "model_grid_distance_km",
              "model_value_probe_month_2020_07", "evidence", "retrieval_date"]
    rows = []
    for pid in sorted(obs):
        o, m, p = obs[pid], mod.get(pid, {}), ports.get(pid, {})
        for key, label, model_col, model_desc in PARAMETERS:
            first = o.get(f"{key}_first_obs", "")
            last = o.get(f"{key}_last_obs", "")
            f, l = parse_date(first), parse_date(last)
            years = round((l - f).days / 365.25, 1) if (f and l) else ""
            active = ("yes" if (l and (RETRIEVAL_DATE - l).days / 365.25 <= ACTIVE_WINDOW_YEARS)
                      else ("no" if l else ""))
            verdict, evidence = classify(o.get(f"{key}_distance_km", ""), first, last,
                                         m.get(model_col, ""))
            value_col = {"sal": "model_sal_value", "temp": "model_temp_value",
                         "turb": "bgc_kd_value", "dox": "bgc_o2_value"}[key]
            rows.append({
                "port_id": pid,
                "port_name": p.get("port_name", ""),
                "country": p.get("country", ""),
                "parameter": label,
                "verdict": verdict,
                "observed_platform": o.get(f"{key}_platform", ""),
                "observed_distance_km": o.get(f"{key}_distance_km", ""),
                "observed_first_obs": first[:10] if first else "",
                "observed_last_obs": last[:10] if last else "",
                "observed_record_years": years,
                "observed_active": active,
                "model_product_id": m.get("model_product_id", ""),
                "model_variable": model_desc,
                "model_grid_distance_km": m.get(model_col, ""),
                "model_value_probe_month_2020_07": m.get(value_col, ""),
                "evidence": evidence,
                "retrieval_date": RETRIEVAL_DATE.isoformat(),
            })

    os.makedirs(os.path.dirname(os.path.abspath(args.out_csv)), exist_ok=True)
    with open(args.out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    tally = {}
    for r in rows:
        tally.setdefault(r["parameter"], {}).setdefault(r["verdict"], 0)
        tally[r["parameter"]][r["verdict"]] += 1
    print("wrote", args.out_csv, f"({len(rows)} port x parameter rows)")
    for k, v in tally.items():
        print(f"  {k:20s} {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
