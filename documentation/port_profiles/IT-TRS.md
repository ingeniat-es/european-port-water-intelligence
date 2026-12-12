# Port Environmental Profile — Trieste (`IT-TRS`)

**Country:** Italy · **Coordinates:** `45.658900, 13.763600` · **Port type:** port

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 4.5 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 479 | 37.2 | 37.3 | 36.0–38.1 | 34.4–38.4 | 1987-01→2026-11 | 0 |
| Water temperature | °C | 479 | 16.7 | 16.4 | 7.84–25.9 | 5.75–27.5 | 1987-01→2026-11 | 0 |
| Dissolved oxygen | mmol m⁻³ | 332 | 257.8 | 257.6 | 228.5–286.6 | 221.2–299.5 | 1999-01→2026-08 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 37.3 PSU | 37.1 PSU | 37.1 PSU | 37.2 PSU |
| Water temperature | 9.64 °C | 13.2 °C | 24.3 °C | 19.4 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*

| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Salinity | `unspecified_depth` | PSU | 1 | 5,830 | 35.6 | 35.6 | 35.6–35.6 | 23.9 | 2020-07→2020-07 | 0 | 0 |
| Water temperature | `surface_le15m` | °C | 3 | 3 | 22.7 | 22.7 | 22.2–23.1 | 1.40 | 2013-07→2013-07 | 0 | 0 |
| Water temperature | `unspecified_depth` | °C | 55 | 379,336 | 17.7 | 17.7 | 10.1–25.0 | 1.81 | 2013-07→2020-07 | 0 | 0 |

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Turbidity gap:** No modelled turbidity proxy or in-situ turbidity sensor available for this port.
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023), EMODnet Physics (SR-001…SR-003, SR-031) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
