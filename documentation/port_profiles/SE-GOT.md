# Port Environmental Profile — Gothenburg (`SE-GOT`)

**Country:** Sweden · **Coordinates:** `57.700000, 11.930000` · **Port type:** seaport

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 5.7 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 405 | 3.76 | 3.45 | 1.40–6.90 | 0.18–9.33 | 1993-01→2026-09 | 0 |
| Water temperature | °C | 405 | 9.11 | 9.26 | 0.17–18.5 | -0.32–19.9 | 1993-01→2026-09 | 0 |
| Dissolved oxygen | mmol m⁻³ | 405 | 355.7 | 348.9 | 283.0–439.7 | 269.2–464.9 | 1993-01→2026-09 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 4.01 PSU | 3.67 PSU | 3.01 PSU | 4.37 PSU |
| Water temperature | 1.77 °C | 5.75 °C | 16.9 °C | 12.0 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*

| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Salinity | `surface_le15m` | PSU | 21 | 11,730 | 23.8 | 23.8 | 19.9–28.5 | 47.6 | 2016-04→2017-12 | 0 | 0 |
| Water temperature | `surface_le15m` | °C | 21 | 11,730 | 11.1 | 11.1 | 1.33–18.8 | 47.6 | 2016-04→2017-12 | 0 | 0 |
| Turbidity (in-situ) | `surface_le15m` | NTU | 21 | 11,267 | 0.99 | 2.01 | 0.30–22.3 | 47.6 | 2016-04→2017-12 | 1 | 0 |
| Dissolved oxygen | `surface_le15m` | ml/l | 21 | 11,491 | 5.87 | 5.87 | 2.63–9.02 | 47.6 | 2016-04→2017-12 | 0 | 0 |

*Note: `150` additional deep-profile (`subsurface_gt15m`) monthly rows exist in `monthly_observations.csv` and are excluded from this surface BWMS intake summary.*

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 1 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023), EMODnet Physics (SR-001…SR-003, SR-031) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
