# Port Environmental Profile — Copenhagen (`DK-CPH`)

**Country:** Denmark · **Coordinates:** `55.671800, 12.581700` · **Port type:** port

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 4.5 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 405 | 11.4 | 11.1 | 8.73–15.3 | 7.23–18.0 | 1993-01→2026-09 | 0 |
| Water temperature | °C | 405 | 9.68 | 9.61 | 1.33–18.3 | -0.28–20.7 | 1993-01→2026-09 | 0 |
| Dissolved oxygen | mmol m⁻³ | 405 | 334.2 | 331.5 | 276.6–406.9 | 265.1–423.7 | 1993-01→2026-09 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 12.6 PSU | 10.4 PSU | 10.8 PSU | 11.9 PSU |
| Water temperature | 3.33 °C | 6.59 °C | 16.9 °C | 11.9 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*

| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Salinity | `surface_le15m` | PSU | 68 | 235,164 | 11.5 | 11.5 | 8.44–19.3 | 17.2 | 2025-02→2026-12 | 0 | 0 |
| Water temperature | `surface_le15m` | °C | 265 | 1,025,400 | 10.6 | 10.6 | 0.76–21.1 | 8.09 | 2007-01→2026-12 | 0 | 0 |

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Turbidity gap:** No modelled turbidity proxy or in-situ turbidity sensor available for this port.
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023), EMODnet Physics (SR-001…SR-003, SR-031) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
