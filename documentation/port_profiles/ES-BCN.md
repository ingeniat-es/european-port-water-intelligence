# Port Environmental Profile — Barcelona (`ES-BCN`)

**Country:** Spain · **Coordinates:** `41.350000, 2.166667` · **Port type:** seaport

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 3.5 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 479 | 38.0 | 38.1 | 37.7–38.3 | 37.2–38.4 | 1987-01→2026-11 | 2 |
| Water temperature | °C | 479 | 18.3 | 17.2 | 12.9–25.8 | 12.4–28.4 | 1987-01→2026-11 | 0 |
| Dissolved oxygen | mmol m⁻³ | 332 | 235.6 | 237.9 | 212.4–256.8 | 206.4–261.3 | 1999-01→2026-08 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 38.1 PSU | 38.1 PSU | 37.9 PSU | 37.9 PSU |
| Water temperature | 14.0 °C | 14.8 °C | 23.6 °C | 20.8 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*

| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Salinity | `unspecified_depth` | PSU | 142 | 176,213 | 37.9 | 37.8 | 34.6–38.3 | 39.3 | 2010-03→2023-07 | 8 | 0 |
| Water temperature | `surface_le15m` | °C | 1 | 4 | 29.1 | 29.1 | 29.1–29.1 | 4.40 | 2011-05→2011-05 | 0 | 0 |
| Water temperature | `unspecified_depth` | °C | 146 | 191,393 | 17.5 | 17.5 | 12.0–28.6 | 38.8 | 2010-03→2023-07 | 0 | 0 |
| Turbidity (in-situ) | `unspecified_depth` | NTU | 12 | 14,570 | 140.0 | 140.0 | 1.21–336.9 | 39.3 | 2022-08→2023-07 | 0 | 14,570 |
| pH | `unspecified_depth` | pH | 12 | 14,898 | 6.72 | 6.72 | 6.57–6.88 | 39.3 | 2022-08→2023-07 | 0 | 14,898 |

*Note: `5` additional deep-profile (`subsurface_gt15m`) monthly rows exist in `monthly_observations.csv` and are excluded from this surface BWMS intake summary.*

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 2 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 8 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023), EMODnet Physics (SR-001…SR-003, SR-031) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
