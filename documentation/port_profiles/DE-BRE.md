# Port Environmental Profile — Bremen (`DE-BRE`)

**Country:** Germany · **Coordinates:** `53.570000, 8.544000` · **Port type:** seaport

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 7.4 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 405 | 16.2 | 16.5 | 11.5–20.3 | 8.84–22.5 | 1993-01→2026-09 | 0 |
| Water temperature | °C | 405 | 10.8 | 10.9 | 1.12–20.5 | -0.73–22.4 | 1993-01→2026-09 | 0 |
| Turbidity proxy (attenuation) | m⁻¹ | 405 | 0.52 | 0.51 | 0.45–0.65 | 0.41–0.71 | 1993-01→2026-09 | 0 |
| Dissolved oxygen | mmol m⁻³ | 405 | 311.6 | 301.4 | 241.5–391.6 | 227.1–432.3 | 1993-01→2026-09 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 16.3 PSU | 13.8 PSU | 16.4 PSU | 18.3 PSU |
| Water temperature | 2.83 °C | 8.59 °C | 19.1 °C | 12.7 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*

| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Salinity | `surface_le15m` | PSU | 1 | 1 | 20.0 | 20.0 | 20.0–20.0 | 35.8 | 2010-11→2010-11 | 0 | 0 |
| Salinity | `unspecified_depth` | PSU | 172 | 589,960 | 18.8 | 18.8 | 8.03–25.6 | 35.8 | 2010-11→2025-05 | 0 | 0 |
| Water temperature | `surface_le15m` | °C | 1 | 1 | 8.35 | 8.35 | 8.35–8.35 | 35.8 | 2010-11→2010-11 | 0 | 0 |
| Water temperature | `unspecified_depth` | °C | 174 | 601,970 | 11.3 | 11.3 | 1.85–21.1 | 35.8 | 2010-11→2025-05 | 0 | 0 |
| Turbidity (in-situ) | `unspecified_depth` | NTU | 149 | 513,346 | 18.0 | 18.4 | 0.57–80.6 | 35.8 | 2011-01→2024-11 | 1 | 0 |
| pH | `surface_le15m` | pH | 1 | 1 | 8.06 | 8.06 | 8.06–8.06 | 35.8 | 2010-11→2010-11 | 0 | 0 |
| pH | `unspecified_depth` | pH | 174 | 594,422 | 8.03 | 8.03 | 7.73–8.38 | 35.8 | 2010-11→2025-05 | 3 | 0 |

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 4 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023), EMODnet Physics (SR-001…SR-003, SR-031) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
