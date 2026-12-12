# Port Environmental Profile — Genoa (`IT-GEN`)

**Country:** Italy · **Coordinates:** `44.404167, 8.904167` · **Port type:** seaport

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 2.5 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 479 | 38.0 | 38.0 | 37.7–38.3 | 37.5–38.5 | 1987-01→2026-11 | 0 |
| Water temperature | °C | 479 | 18.8 | 18.2 | 13.4–26.2 | 12.8–28.8 | 1987-01→2026-11 | 0 |
| Dissolved oxygen | mmol m⁻³ | 332 | 234.2 | 235.1 | 216.5–252.3 | 210.3–257.8 | 1999-01→2026-08 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 38.0 PSU | 37.9 PSU | 38.0 PSU | 38.1 PSU |
| Water temperature | 14.6 °C | 15.4 °C | 24.3 °C | 21.0 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*

| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Salinity | `unspecified_depth` | PSU | 1 | 10 | 37.3 | 37.3 | 37.3–37.3 | 12.8 | 2023-04→2023-04 | 0 | 0 |
| Water temperature | `surface_le15m` | °C | 1 | 1 | 15.2 | 15.2 | 15.2–15.2 | 1.82 | 2014-04→2014-04 | 0 | 0 |
| Water temperature | `unspecified_depth` | °C | 14 | 3,731 | 19.7 | 19.7 | 13.0–28.4 | 2.60 | 2014-04→2023-04 | 0 | 0 |

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Turbidity gap:** No modelled turbidity proxy or in-situ turbidity sensor available for this port.
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023), EMODnet Physics (SR-001…SR-003, SR-031) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
