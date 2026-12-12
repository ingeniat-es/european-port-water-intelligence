# Port Environmental Profile — Antwerp (`BE-ANR`)

**Country:** Belgium · **Coordinates:** `51.270000, 4.336670` · **Port type:** seaport

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 70.5 km from port (offshore (>25 km from port)). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 405 | 29.6 | 29.8 | 27.7–31.0 | 24.9–32.2 | 1993-01→2026-09 | 0 |
| Water temperature | °C | 405 | 11.9 | 11.5 | 4.95–19.4 | 2.09–21.0 | 1993-01→2026-09 | 0 |
| Turbidity proxy (attenuation) | m⁻¹ | 405 | 0.28 | 0.28 | 0.25–0.39 | 0.23–0.41 | 1993-01→2026-09 | 41 |
| Dissolved oxygen | mmol m⁻³ | 405 | 270.8 | 273.7 | 226.0–314.0 | 211.5–345.7 | 1993-01→2026-09 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 29.6 PSU | 29.3 PSU | 29.5 PSU | 30.0 PSU |
| Water temperature | 6.37 °C | 8.75 °C | 17.6 °C | 14.8 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 41 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
