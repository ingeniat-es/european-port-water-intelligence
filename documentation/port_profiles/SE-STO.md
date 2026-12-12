# Port Environmental Profile — Stockholm (`SE-STO`)

**Country:** Sweden · **Coordinates:** `59.343080, 18.111480` · **Port type:** port

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 0.8 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 405 | 0.01 | 0.01 | 0.01–0.04 | 0.01–0.19 | 1993-01→2026-09 | 59 |
| Water temperature | °C | 405 | 9.19 | 8.20 | 0.02–20.7 | -0.00–23.2 | 1993-01→2026-09 | 0 |
| Dissolved oxygen | mmol m⁻³ | 405 | 364.9 | 361.7 | 278.1–455.9 | 265.5–470.0 | 1993-01→2026-09 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 0.01 PSU | 0.01 PSU | 0.02 PSU | 0.02 PSU |
| Water temperature | 0.70 °C | 6.73 °C | 19.2 °C | 10.0 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*

| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Salinity | `surface_le15m` | PSU | 1 | 1 | 5.25 | 5.25 | 5.25–5.25 | 36.1 | 2016-11→2016-11 | 0 | 0 |
| Salinity | `unspecified_depth` | PSU | 14 | 32,249 | 5.36 | 5.36 | 5.02–5.55 | 48.2 | 2016-11→2018-04 | 0 | 0 |
| Water temperature | `surface_le15m` | °C | 5 | 2,183 | 11.9 | 11.9 | 5.31–17.1 | 31.9 | 2026-08→2026-12 | 0 | 0 |
| Water temperature | `unspecified_depth` | °C | 55 | 57,119 | 8.26 | 8.26 | 1.08–18.0 | 36.1 | 2016-11→2026-08 | 0 | 0 |

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 59 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Turbidity gap:** No modelled turbidity proxy or in-situ turbidity sensor available for this port.
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023), EMODnet Physics (SR-001…SR-003, SR-031) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
