# Port Environmental Profile — Bilbao (`ES-BIL`)

**Country:** Spain · **Coordinates:** `43.352400, -3.048900` · **Port type:** port

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 4.8 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 403 | 34.6 | 34.6 | 33.8–35.2 | 33.1–35.6 | 1993-01→2026-07 | 0 |
| Water temperature | °C | 403 | 16.4 | 15.8 | 12.0–21.8 | 11.2–23.5 | 1993-01→2026-07 | 0 |
| Turbidity proxy (Kd490) | m⁻¹ | 402 | 0.12 | 0.12 | 0.08–0.18 | 0.07–0.21 | 1993-01→2026-06 | 0 |
| Dissolved oxygen | mmol m⁻³ | 402 | 258.3 | 256.6 | 241.1–278.3 | 233.5–287.1 | 1993-01→2026-06 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 34.6 PSU | 34.2 PSU | 34.5 PSU | 34.9 PSU |
| Water temperature | 12.8 °C | 14.1 °C | 20.5 °C | 18.1 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*

| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Salinity | `surface_le15m` | PSU | 93 | 1,123 | 34.8 | 34.8 | 33.7–35.5 | 48.7 | 2023-11→2025-04 | 0 | 0 |
| Water temperature | `surface_le15m` | °C | 153 | 2,902 | 17.3 | 17.3 | 13.3–23.0 | 47.9 | 2010-06→2025-04 | 0 | 0 |

*Note: `11,447` additional deep-profile (`subsurface_gt15m`) monthly rows exist in `monthly_observations.csv` and are excluded from this surface BWMS intake summary.*

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023), EMODnet Physics (SR-001…SR-003, SR-031) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
