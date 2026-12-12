#!/usr/bin/env python
"""T-007: Atlas visualisations — interactive Leaflet map, 30 port profiles, dashboard.

Reads (read-only):
  data/processed/port_environmental_summary.csv   (T-006 output; channel & depth_layer separated)
  data/processed/seasonal_profiles.csv            (T-006 output)
  data/processed/t006_run_stats.json              (T-006 QC/spatial audit metadata)
  data/reference/port_coordinates.csv             (T-002 output)
  data/reference/t005_modelled_manifest.csv       (grid points + distances)

Writes:
  visualizations/atlas_map.html                   interactive Leaflet map (both channels, never merged)
  visualizations/dashboard.html                   atlas dashboard (30-port coverage + BWMS screening table)
  documentation/port_profiles/<PORT_ID>.md        30 individual port profiles (MODELLED & OBSERVED separate)

Rules honoured (shared/quality_control/data-quality-rules.md):
- MODELLED and OBSERVED channels are NEVER merged; shown in separate sections/rows.
- Subsurface (>15 m) glider/profiler rows are excluded from surface BWMS intake summaries
  and documented honestly when present.
- Flagged anomalies are never hidden: clean mean (`value_mean_excl_outliers`) is displayed
  alongside explicit flag counts when anomalies occur (e.g. RO-CTN turbidity sensor spike).
- Nearest model grid point distance is displayed on every port.

Reproducible: /tmp/cmvenv/bin/python scripts/t007_build_visualizations.py
"""
import csv
import html
import json
import os
from collections import defaultdict

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROC = os.path.join(PROJ, "data", "processed")
REF = os.path.join(PROJ, "data", "reference")
VIZ = os.path.join(PROJ, "visualizations")
PROFILES = os.path.join(PROJ, "documentation", "port_profiles")
os.makedirs(VIZ, exist_ok=True)
os.makedirs(PROFILES, exist_ok=True)

TODAY = "2026-12-12"

coords = {r["port_id"]: r for r in csv.DictReader(open(os.path.join(REF, "port_coordinates.csv")))}
summ_rows = list(csv.DictReader(open(os.path.join(PROC, "port_environmental_summary.csv"))))
seas_rows = list(csv.DictReader(open(os.path.join(PROC, "seasonal_profiles.csv"))))
man = list(csv.DictReader(open(os.path.join(REF, "t005_modelled_manifest.csv"))))
run_stats = json.load(open(os.path.join(PROC, "t006_run_stats.json")))

# Nearest model grid point per port
grid = {}
for r in man:
    pid = r["port_id"]
    if pid not in grid or (r.get("distance_from_port_km") and
                           float(r["distance_from_port_km"]) < float(grid[pid]["distance_from_port_km"] or 1e9)):
        grid[pid] = r

PARAM_ORDER = [
    "salinity", "temperature", "turbidity", "turbidity_proxy_attn",
    "turbidity_proxy_kd", "dissolved_oxygen", "ph",
]
PARAM_LABEL = {
    "salinity": "Salinity",
    "temperature": "Water temperature",
    "turbidity": "Turbidity (in-situ)",
    "turbidity_proxy_attn": "Turbidity proxy (attenuation)",
    "turbidity_proxy_kd": "Turbidity proxy (Kd490)",
    "dissolved_oxygen": "Dissolved oxygen",
    "ph": "pH",
}
UNIT_FIX = {
    "psu": "PSU", "1e-3": "PSU", "0.001": "PSU",
    "degC": "°C", "degrees_C": "°C", "degree_Celsius": "°C",
    "mmol m-3": "mmol m⁻³", "NTU": "NTU", "m-1": "m⁻¹", "1": "pH",
}

# Organise surface/coastal rows separately from subsurface (>15m)
# For OBSERVED, keep all surface_le15m / unspecified_depth rows; when a port has both
# surface_le15m and unspecified_depth for the same (var, unit), prefer the one with more months
# for the compact map popup, and display ALL surface/coastal rows in the full port profile.
by_port_mod = defaultdict(dict)          # pid -> std_var -> row
by_port_obs_all = defaultdict(list)      # pid -> list of surface/unspecified core rows
by_port_obs_best = defaultdict(dict)     # pid -> std_var -> best surface/unspecified row (by n_obs)
by_port_subsurface = defaultdict(int)    # pid -> count of subsurface_gt15m rows

for r in summ_rows:
    pid = r["port_id"]
    ch = r["channel"]
    sv = r["standard_variable"]
    dl = r.get("depth_layer", "surface_le15m")
    if ch == "MODELLED":
        by_port_mod[pid][sv] = r
    elif ch == "OBSERVED":
        if dl == "subsurface_gt15m":
            by_port_subsurface[pid] += int(r["n_obs"])
            continue
        if sv in PARAM_ORDER:
            by_port_obs_all[pid].append(r)
            cur = by_port_obs_best[pid].get(sv)
            if cur is None or int(r["n_obs"]) > int(cur["n_obs"]):
                by_port_obs_best[pid][sv] = r

# Seasonal lookup for modelled surface salinity & temperature
seas_mod = defaultdict(lambda: defaultdict(dict))  # pid -> std_var -> season -> row
for r in seas_rows:
    if r["channel"] == "MODELLED" and r["standard_variable"] in ("salinity", "temperature"):
        seas_mod[r["port_id"]][r["standard_variable"]][r["season"]] = r


def fmt(v, nd=1):
    try:
        f = float(v)
        return f"{f:,.{nd}f}" if abs(f) >= 10 else f"{f:.{nd + 1}f}"
    except (TypeError, ValueError):
        return "—"


def clean_mean(r):
    """Use mean excluding flagged anomalies when available, otherwise raw mean."""
    v = r.get("value_mean_excl_outliers")
    if v not in (None, "", "nan", "NaN"):
        return v
    return r.get("value_mean")


def obs_type_note(pid):
    g = grid.get(pid)
    if g and g.get("distance_from_port_km"):
        d = float(g["distance_from_port_km"])
        loc = "near-port" if d <= 25 else "offshore (>25 km from port)"
        return f"modelled at grid point {d:.1f} km from port ({loc})"
    return "modelled"


def map_popup(pid):
    c = coords.get(pid, {})
    lines = [
        f"<b>{html.escape(c.get('port_name', pid))}</b> ({pid})<br>",
        f"{html.escape(c.get('country', ''))} · {c.get('latitude')}, {c.get('longitude')}<br>",
    ]
    mods = by_port_mod.get(pid, {})
    if mods:
        lines.append("<b>Modelled (CMEMS, surface):</b><br>")
        for p in PARAM_ORDER:
            r = mods.get(p)
            if r:
                u = UNIT_FIX.get(r["unit"], r["unit"])
                lines.append(
                    f"&nbsp;• {PARAM_LABEL[p]}: mean {fmt(clean_mean(r))} {u}, "
                    f"range {fmt(r['value_min'])}–{fmt(r['value_max'])} "
                    f"(n={r['n_obs']}, {r['time_start'][:4]}–{r['time_end'][:4]})<br>"
                )
    obs = by_port_obs_best.get(pid, {})
    if obs:
        lines.append("<b>Observed (EMODnet, ≤60 km):</b><br>")
        for p in PARAM_ORDER:
            r = obs.get(p)
            if r:
                u = UNIT_FIX.get(r["unit"], r["unit"])
                nout = int(r.get("n_outliers") or 0)
                flag_txt = f" [{nout} flagged excl.]" if nout else ""
                lines.append(
                    f"&nbsp;• {PARAM_LABEL[p]}: mean {fmt(clean_mean(r))} {u}{flag_txt} "
                    f"(n={r['n_obs']} mo, {fmt(r['distance_mean_km'])} km)<br>"
                )
    else:
        lines.append("<i>Observed (EMODnet ≤60 km): no core in-situ series.</i><br>")
    if grid.get(pid):
        lines.append(f"<i>{obs_type_note(pid)}</i>")
    return "".join(lines)


def build_map():
    markers = []
    for pid, c in coords.items():
        lat, lon = float(c["latitude"]), float(c["longitude"])
        has_obs = bool(by_port_obs_best.get(pid))
        markers.append({
            "lat": lat, "lon": lon, "name": c["port_name"], "pid": pid,
            "has_obs": has_obs, "pop": map_popup(pid),
        })
    grid_pts = []
    for pid, g in grid.items():
        try:
            grid_pts.append([float(g["grid_point_lat"]), float(g["grid_point_lon"]), pid])
        except (TypeError, ValueError):
            continue
    data = json.dumps({"markers": markers, "grid": grid_pts})
    tpl = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>European Port Water Intelligence Atlas — Map</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<style>body{margin:0;font-family:system-ui,sans-serif}#map{position:absolute;top:0;bottom:0;width:100%}
.hdr{position:absolute;top:10px;left:60px;z-index:1000;background:#fff;padding:10px 14px;border-radius:8px;box-shadow:0 1px 4px #0003;max-width:460px}
.hdr h1{font-size:15px;margin:0;color:#0f2438}.hdr p{font-size:11.5px;margin:4px 0 0;color:#4d5f72}
.leg{position:absolute;bottom:20px;left:10px;z-index:1000;background:#fff;padding:9px 12px;border-radius:8px;font-size:12px;box-shadow:0 1px 4px #0003;line-height:1.5}</style>
</head><body>
<div class="hdr"><h1>European Port Water Intelligence Atlas</h1>
<p>30 European ports · Copernicus Marine modelled (30/30) + EMODnet Physics in-situ observed (≤60 km, strictly separate) · click any port for statistics</p></div>
<div id="map"></div>
<div class="leg"><b>Legend</b><br>
<span style="color:#16a34a">●</span> green: port with modelled + core observed data<br>
<span style="color:#d97706">●</span> amber: port with modelled data only (no core in-situ ≤60 km)<br>
<span style="color:#1f77b4">○</span> blue ring: nearest Copernicus Marine model grid point<br>
<i>Channels never merged. Data: Copernicus Marine + EMODnet Physics. Tiles: © OpenStreetMap contributors.</i></div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const D = __DATA__;
const map = L.map('map').setView([51.5, 9], 4);
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',
  {attribution: '© OpenStreetMap contributors', maxZoom: 18}).addTo(map);
D.grid.forEach(g => L.circleMarker([g[0], g[1]], {radius: 4, color: '#1f77b4', fill: false, weight: 1.5})
  .addTo(map).bindTooltip('CMEMS model grid point — ' + g[2]));
D.markers.forEach(m => {
  const col = m.has_obs ? '#16a34a' : '#d97706';
  L.circleMarker([m.lat, m.lon], {radius: 7, color: '#0f2438', weight: 1.5, fillColor: col, fillOpacity: 0.9})
    .addTo(map).bindPopup(m.pop, {maxWidth: 360}).bindTooltip(m.name + ' (' + m.pid + ')');
});
</script></body></html>"""
    with open(os.path.join(VIZ, "atlas_map.html"), "w") as f:
        f.write(tpl.replace("__DATA__", data))
    return len(markers), len(grid_pts)


def build_profile(pid):
    c = coords.get(pid, {})
    mods = by_port_mod.get(pid, {})
    obs_list = sorted(by_port_obs_all.get(pid, []), key=lambda x: (PARAM_ORDER.index(x["standard_variable"]), x["depth_layer"]))
    sub_n = by_port_subsurface.get(pid, 0)

    L = [
        f"# Port Environmental Profile — {c.get('port_name', pid)} (`{pid}`)\n",
        f"**Country:** {c.get('country', '?')} · **Coordinates:** `{c.get('latitude')}, {c.get('longitude')}` · "
        f"**Port type:** {c.get('port_type', 'seaport')}\n",
        "## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)\n",
        f"*{obs_type_note(pid)}. Modelled grid outputs are not in-port measurements.*\n",
        "| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |",
        "|---|---|---:|---:|---:|---|---|---|---:|",
    ]
    for p in PARAM_ORDER:
        r = mods.get(p)
        if not r:
            continue
        u = UNIT_FIX.get(r["unit"], r["unit"])
        L.append(
            f"| {PARAM_LABEL[p]} | {u} | {r['n_obs']} | {fmt(clean_mean(r))} | {fmt(r['value_median'])} | "
            f"{fmt(r['value_p05'])}–{fmt(r['value_p95'])} | {fmt(r['value_min'])}–{fmt(r['value_max'])} | "
            f"{r['time_start'][:7]}→{r['time_end'][:7]} | {r['n_outliers']} |"
        )

    # Seasonal profile (DJF/MAM/JJA/SON) for modelled salinity & temperature
    sm = seas_mod.get(pid, {})
    if sm:
        L.append("\n### Seasonal Climatology (Modelled Surface)\n")
        L.append("| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |")
        L.append("|---|---:|---:|---:|---:|")
        for p in ("salinity", "temperature"):
            if p not in sm:
                continue
            u = UNIT_FIX.get(mods[p]["unit"], mods[p]["unit"]) if p in mods else ""
            vals = [f"{fmt(sm[p][s]['value_mean'])} {u}" if s in sm[p] else "—" for s in ("DJF", "MAM", "JJA", "SON")]
            L.append(f"| {PARAM_LABEL[p]} | {' | '.join(vals)} |")

    L.append("\n## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)\n")
    if obs_list:
        L.append("*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*\n")
        L.append("| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |")
        L.append("|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|")
        for r in obs_list:
            p = r["standard_variable"]
            u = UNIT_FIX.get(r["unit"], r["unit"])
            L.append(
                f"| {PARAM_LABEL[p]} | `{r['depth_layer']}` | {u} | {r['n_obs']} | {int(float(r['n_raw_samples'])):,} | "
                f"{fmt(clean_mean(r))} | {fmt(r['value_mean'])} | {fmt(r['value_min'])}–{fmt(r['value_max'])} | "
                f"{fmt(r['distance_mean_km'])} | {r['time_start'][:7]}→{r['time_end'][:7]} | "
                f"{r['n_outliers']} | {int(float(r.get('n_qc0_unassessed_raw') or 0)):,} |"
            )
    else:
        L.append("No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.")

    if sub_n:
        L.append(f"\n*Note: `{sub_n:,}` additional deep-profile (`subsurface_gt15m`) monthly rows exist in `monthly_observations.csv` and are excluded from this surface BWMS intake summary.*")

    n_mod_out = sum(int(r.get("n_outliers") or 0) for r in mods.values())
    n_obs_out = sum(int(r.get("n_outliers") or 0) for r in obs_list)
    L.append("\n## 3. Data Quality & Caveats\n")
    L.append(f"- **Modelled anomalies flagged:** {n_mod_out} (3× IQR within port × parameter; flagged, not removed)")
    L.append(f"- **Observed anomalies flagged:** {n_obs_out} (physical bounds + 3× IQR within port × parameter × depth layer)")
    if pid == "RO-CTN":
        L.append("- **Sensor caveats (`EUXRoCB02`):** Oct 2026 turbidity spike (`28.3M NTU`) flagged `physical_bound_exceeded` (clean mean `25.46 NTU`); dissolved oxygen channel reads constant `0.000 mmol m⁻³` (uncalibrated/offline sensor).")
    if not any(p in mods for p in ("turbidity_proxy_attn", "turbidity_proxy_kd")) and not any(r["standard_variable"] == "turbidity" for r in obs_list):
        L.append("- **Turbidity gap:** No modelled turbidity proxy or in-situ turbidity sensor available for this port.")
    L.append("- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.")
    L.append(
        f"\n**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023)"
        + (", EMODnet Physics (SR-001…SR-003, SR-031)" if obs_list else "")
        + f" · **Updated:** {TODAY} · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`"
    )

    with open(os.path.join(PROFILES, f"{pid}.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    return bool(mods)


def build_dashboard(n_map, n_grid, n_profiles):
    rows = []
    for pid in sorted(coords):
        c = coords[pid]
        mods = by_port_mod.get(pid, {})
        obs = by_port_obs_best.get(pid, {})
        sal_m = f"{fmt(clean_mean(mods['salinity']))} PSU" if "salinity" in mods else "—"
        tmp_m = f"{fmt(clean_mean(mods['temperature']))} °C" if "temperature" in mods else "—"
        sal_o = f"{fmt(clean_mean(obs['salinity']))} PSU ({obs['salinity']['n_obs']}m)" if "salinity" in obs else "—"
        tmp_o = f"{fmt(clean_mean(obs['temperature']))} °C ({obs['temperature']['n_obs']}m)" if "temperature" in obs else "—"
        turb = (f"{fmt(clean_mean(obs['turbidity']))} NTU (obs)" if "turbidity" in obs
                else (f"{fmt(clean_mean(mods['turbidity_proxy_attn']))} m⁻¹ (attn proxy)" if "turbidity_proxy_attn" in mods
                      else (f"{fmt(clean_mean(mods['turbidity_proxy_kd']))} m⁻¹ (Kd490 proxy)" if "turbidity_proxy_kd" in mods
                            else "Gap")))
        rows.append(
            f"<tr><td><a href='../documentation/port_profiles/{pid}.md'>{html.escape(c['port_name'])}</a> <code>{pid}</code></td>"
            f"<td>{html.escape(c['country'])}</td>"
            f"<td>{sal_m}</td><td>{tmp_m}</td>"
            f"<td>{sal_o}</td><td>{tmp_o}</td>"
            f"<td>{turb}</td></tr>"
        )
    tpl = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>European Port Water Intelligence Atlas — Dashboard</title>
<style>body{font-family:system-ui,sans-serif;margin:24px;max-width:1160px;color:#132030}
h1{color:#0f2438;margin-bottom:4px}table{border-collapse:collapse;width:100%;margin-top:14px}
td,th{border:1px solid #dbe3ec;padding:7px 10px;font-size:13px;text-align:left}
th{background:#0f2438;color:#fff}tr:nth-child(even){background:#f6f9fc}
a{color:#0b5ed7;text-decoration:none;font-weight:600}a:hover{text-decoration:underline}
.meta{color:#4d5f72;font-size:13px;margin:4px 0}code{font-size:11.5px;color:#4d5f72}</style></head><body>
<h1>European Port Water Intelligence Atlas</h1>
<p class="meta">Dashboard · updated __DATE__ · <a href="atlas_map.html">Open Interactive Leaflet Map</a> (__MAP__ ports, __GRID__ CMEMS model grid points) · __PROFILES__ port profiles · <a href="../documentation/t006-data-quality-report.md">T-006 Data Quality Report</a></p>
<p class="meta"><b>Strict channel separation:</b> Modelled columns = Copernicus Marine surface monthly reanalysis (30/30 ports, 41,228 rows). Observed columns = EMODnet Physics in-situ platforms within 60 km (18,608 rows, subsurface &gt;15 m excluded here, flagged anomalies excluded from displayed clean means). Channels are never merged.</p>
<table>
<thead><tr><th>Port</th><th>Country</th><th>Modelled Salinity</th><th>Modelled Temp</th><th>Observed Salinity (≤60 km)</th><th>Observed Temp (≤60 km)</th><th>Turbidity / Proxy</th></tr></thead>
<tbody>
__ROWS__
</tbody></table></body></html>"""
    out = (tpl.replace("__DATE__", TODAY).replace("__MAP__", str(n_map))
           .replace("__GRID__", str(n_grid)).replace("__PROFILES__", str(n_profiles))
           .replace("__ROWS__", "\n".join(rows)))
    with open(os.path.join(VIZ, "dashboard.html"), "w") as f:
        f.write(out)


def main():
    n_map, n_grid = build_map()
    n_prof = sum(1 for pid in coords if build_profile(pid))
    build_dashboard(n_map, n_grid, n_prof)
    print(json.dumps({
        "map_markers": n_map,
        "grid_points": n_grid,
        "profiles": n_prof,
        "ports_with_modelled_salinity_temp": sum(1 for p in coords if "salinity" in by_port_mod.get(p, {}) and "temperature" in by_port_mod.get(p, {})),
        "ports_with_core_observed": sum(1 for p in coords if by_port_obs_best.get(p)),
    }, indent=2))


if __name__ == "__main__":
    main()
