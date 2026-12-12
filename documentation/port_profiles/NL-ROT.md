# Port Environmental Profile — Rotterdam (`NL-ROT`)

**Country:** Netherlands · **Coordinates:** `51.885000, 4.286700` · **Port type:** seaport

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 23.6 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 405 | 27.3 | 27.4 | 23.8–29.7 | 20.4–30.7 | 1993-01→2026-09 | 0 |
| Water temperature | °C | 405 | 12.0 | 11.9 | 4.84–19.7 | 1.70–21.0 | 1993-01→2026-09 | 0 |
| Turbidity proxy (attenuation) | m⁻¹ | 405 | 0.29 | 0.28 | 0.24–0.38 | 0.21–0.40 | 1993-01→2026-09 | 0 |
| Dissolved oxygen | mmol m⁻³ | 405 | 281.6 | 281.6 | 231.1–333.7 | 221.3–374.7 | 1993-01→2026-09 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 26.4 PSU | 26.8 PSU | 27.5 PSU | 28.5 PSU |
| Water temperature | 6.33 °C | 8.91 °C | 17.9 °C | 14.9 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

*Observed platform measurements within 60 km of port coordinates (surface ≤15 m or coastal unspecified-depth sensors; strictly separate from modelled channel).*

| Parameter | Depth Layer | Unit | Months | Raw Samples | Mean (clean) | Mean (all) | Min–Max | Mean Dist (km) | Period | Flagged | QC=0 Raw |
|---|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|
| Salinity | `unspecified_depth` | PSU | 103 | 931,036 | 19.4 | 19.4 | 9.85–36.1 | 15.5 | 2011-05→2026-09 | 0 | 0 |
| Water temperature | `surface_le15m` | °C | 12 | 144 | 11.2 | 11.2 | 7.77–14.6 | 15.5 | 2011-05→2026-12 | 0 | 0 |
| Water temperature | `unspecified_depth` | °C | 351 | 2,816,532 | 12.9 | 12.9 | 3.50–21.5 | 15.5 | 2011-05→2026-12 | 0 | 0 |

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023), EMODnet Physics (SR-001…SR-003, SR-031) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
