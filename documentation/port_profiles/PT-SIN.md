# Port Environmental Profile — Sines (`PT-SIN`)

**Country:** Portugal · **Coordinates:** `37.950000, -8.866667` · **Port type:** deep water port

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 2.0 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 403 | 36.0 | 36.0 | 35.7–36.2 | 35.0–36.5 | 1993-01→2026-07 | 1 |
| Water temperature | °C | 403 | 16.9 | 16.7 | 14.6–19.5 | 13.5–21.1 | 1993-01→2026-07 | 0 |
| Turbidity proxy (Kd490) | m⁻¹ | 402 | 0.07 | 0.07 | 0.05–0.13 | 0.04–0.19 | 1993-01→2026-06 | 18 |
| Dissolved oxygen | mmol m⁻³ | 402 | 245.5 | 245.3 | 236.1–255.4 | 229.6–262.9 | 1993-01→2026-06 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 35.9 PSU | 35.9 PSU | 36.1 PSU | 36.1 PSU |
| Water temperature | 15.7 °C | 15.9 °C | 17.7 °C | 18.4 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 19 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
