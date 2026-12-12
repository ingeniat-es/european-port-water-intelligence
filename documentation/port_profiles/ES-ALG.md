# Port Environmental Profile — Algeciras (`ES-ALG`)

**Country:** Spain · **Coordinates:** `36.130150, -5.441490` · **Port type:** seaport

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 2.8 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 479 | 36.4 | 36.4 | 36.2–36.7 | 36.0–36.9 | 1987-01→2026-11 | 0 |
| Water temperature | °C | 479 | 17.7 | 17.1 | 15.0–21.5 | 14.2–23.7 | 1987-01→2026-11 | 0 |
| Dissolved oxygen | mmol m⁻³ | 332 | 240.2 | 240.4 | 232.3–248.5 | 218.9–252.7 | 1999-01→2026-08 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 36.5 PSU | 36.5 PSU | 36.4 PSU | 36.4 PSU |
| Water temperature | 15.7 °C | 16.2 °C | 20.0 °C | 18.8 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Turbidity gap:** No modelled turbidity proxy or in-situ turbidity sensor available for this port.
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
