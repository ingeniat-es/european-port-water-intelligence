# Port Environmental Profile — Lisbon (`PT-LIS`)

**Country:** Portugal · **Coordinates:** `38.698900, -9.169170` · **Port type:** port

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 11.6 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 403 | 31.9 | 32.3 | 27.6–33.6 | 20.6–34.9 | 1993-01→2026-07 | 9 |
| Water temperature | °C | 403 | 16.3 | 16.3 | 14.1–18.6 | 13.1–19.6 | 1993-01→2026-07 | 0 |
| Turbidity proxy (Kd490) | m⁻¹ | 402 | 0.08 | 0.08 | 0.06–0.16 | 0.06–0.23 | 1993-01→2026-06 | 26 |
| Dissolved oxygen | mmol m⁻³ | 402 | 250.8 | 250.0 | 242.4–260.2 | 237.3–267.4 | 1993-01→2026-06 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 30.9 PSU | 31.4 PSU | 32.5 PSU | 32.2 PSU |
| Water temperature | 15.1 °C | 15.4 °C | 17.1 °C | 17.6 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 35 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
