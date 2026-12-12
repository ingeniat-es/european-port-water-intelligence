# Port Environmental Profile — Gdansk (`PL-GDN`)

**Country:** Poland · **Coordinates:** `54.383056, 18.665000` · **Port type:** seaport

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 2.9 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 405 | 6.45 | 6.66 | 4.97–7.19 | 3.38–7.58 | 1993-01→2026-09 | 1 |
| Water temperature | °C | 405 | 10.1 | 9.51 | 1.81–19.8 | 0.34–22.2 | 1993-01→2026-09 | 0 |
| Dissolved oxygen | mmol m⁻³ | 405 | 347.1 | 340.9 | 291.3–416.2 | 273.4–443.0 | 1993-01→2026-09 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 6.88 PSU | 5.99 PSU | 6.10 PSU | 6.82 PSU |
| Water temperature | 3.57 °C | 6.58 °C | 17.9 °C | 12.2 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*

| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Dissolved oxygen | `unspecified_depth` | umole/kg | 1 | 1 | 290.9 | 290.9 | 290.9–290.9 | 55.3 | 2025-10→2025-10 | 0 | 0 |

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 1 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Turbidity gap:** No modelled turbidity proxy or in-situ turbidity sensor available for this port.
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023), EMODnet Physics (SR-001…SR-003, SR-031) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
