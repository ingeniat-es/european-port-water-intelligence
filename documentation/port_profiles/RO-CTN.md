# Port Environmental Profile — Constanta (`RO-CTN`)

**Country:** Romania · **Coordinates:** `44.173300, 28.638300` · **Port type:** port

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 2.8 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 406 | 16.6 | 16.9 | 14.5–18.0 | 12.1–18.5 | 1993-01→2026-10 | 0 |
| Water temperature | °C | 406 | 14.4 | 14.2 | 4.19–25.7 | 1.90–28.2 | 1993-01→2026-10 | 0 |
| Dissolved oxygen | mmol m⁻³ | 407 | 307.5 | 308.5 | 242.3–384.0 | 224.6–422.5 | 1993-01→2026-11 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 17.1 PSU | 16.6 PSU | 16.0 PSU | 16.8 PSU |
| Water temperature | 6.19 °C | 10.3 °C | 23.5 °C | 17.5 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*

| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Salinity | `surface_le15m` | PSU | 2 | 32 | 7.48 | 7.48 | 7.25–7.72 | 6.66 | 2026-09→2026-10 | 0 | 0 |
| Salinity | `unspecified_depth` | PSU | 2 | 2,931 | 7.48 | 7.48 | 7.24–7.72 | 6.66 | 2026-09→2026-10 | 0 | 0 |
| Water temperature | `surface_le15m` | °C | 2 | 33 | 19.0 | 19.0 | 18.0–20.1 | 6.66 | 2026-09→2026-10 | 0 | 0 |
| Water temperature | `unspecified_depth` | °C | 2 | 3,053 | 18.8 | 18.8 | 17.9–19.7 | 6.66 | 2026-09→2026-10 | 0 | 0 |
| Turbidity (in-situ) | `surface_le15m` | NTU | 2 | 33 | 31.8 | 31.8 | 26.1–37.5 | 6.66 | 2026-09→2026-10 | 0 | 1 |
| Turbidity (in-situ) | `unspecified_depth` | NTU | 2 | 3,100 | 25.5 | 14,158,794.4 | 25.5–28,317,563.3 | 6.66 | 2026-09→2026-10 | 1 | 157 |
| Dissolved oxygen | `surface_le15m` | mmol m⁻³ | 2 | 5 | 0.00 | 0.00 | 0.00–0.00 | 6.66 | 2026-09→2026-10 | 0 | 0 |
| Dissolved oxygen | `unspecified_depth` | mmol m⁻³ | 2 | 473 | 0.00 | 0.00 | 0.00–0.00 | 6.66 | 2026-09→2026-10 | 0 | 0 |

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 1 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Sensor caveats (`EUXRoCB02`):** Oct 2026 turbidity spike (`28.3M NTU`) flagged `physical_bound_exceeded` (clean mean `25.46 NTU`); dissolved oxygen channel reads constant `0.000 mmol m⁻³` (uncalibrated/offline sensor).
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023), EMODnet Physics (SR-001…SR-003, SR-031) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
