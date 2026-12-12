# Port Environmental Profile — Tarragona (`ES-TAR`)

**Country:** Spain · **Coordinates:** `41.098110, 1.223470` · **Port type:** seaport

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 4.2 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 479 | 38.0 | 38.0 | 37.6–38.3 | 37.1–38.4 | 1987-01→2026-11 | 1 |
| Water temperature | °C | 479 | 18.7 | 17.6 | 12.8–26.2 | 12.2–28.5 | 1987-01→2026-11 | 0 |
| Dissolved oxygen | mmol m⁻³ | 332 | 236.1 | 237.5 | 213.7–257.5 | 209.1–261.0 | 1999-01→2026-08 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 38.0 PSU | 38.0 PSU | 38.0 PSU | 37.9 PSU |
| Water temperature | 14.1 °C | 15.1 °C | 24.3 °C | 21.2 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*

| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Salinity | `surface_le15m` | PSU | 3 | 4 | 37.9 | 37.9 | 37.6–38.1 | 45.0 | 2026-03→2026-12 | 0 | 0 |
| Salinity | `unspecified_depth` | PSU | 146 | 195,258 | 37.9 | 37.8 | 34.6–38.3 | 45.4 | 2010-03→2026-12 | 8 | 0 |
| Water temperature | `surface_le15m` | °C | 3 | 4 | 17.2 | 17.2 | 14.8–18.6 | 45.0 | 2026-03→2026-12 | 0 | 0 |
| Water temperature | `unspecified_depth` | °C | 151 | 214,793 | 17.2 | 17.2 | 9.29–25.6 | 44.3 | 2010-03→2026-12 | 0 | 0 |
| Turbidity (in-situ) | `unspecified_depth` | NTU | 12 | 14,570 | 140.0 | 140.0 | 1.21–336.9 | 45.3 | 2022-08→2023-07 | 0 | 14,570 |
| pH | `unspecified_depth` | pH | 12 | 14,898 | 6.72 | 6.72 | 6.57–6.88 | 45.3 | 2022-08→2023-07 | 0 | 14,898 |

*Note: `5` additional deep-profile (`subsurface_gt15m`) monthly rows exist in `monthly_observations.csv` and are excluded from this surface BWMS intake summary.*

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 1 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 8 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023), EMODnet Physics (SR-001…SR-003, SR-031) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
