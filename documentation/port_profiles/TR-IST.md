# Port Environmental Profile — Istanbul (`TR-IST`)

**Country:** Turkey · **Coordinates:** `41.022800, 28.978340` · **Port type:** port

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 24.7 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 406 | 17.8 | 17.7 | 17.1–18.5 | 15.7–18.8 | 1993-01→2026-10 | 1 |
| Water temperature | °C | 406 | 15.8 | 15.3 | 6.47–25.7 | 4.58–27.9 | 1993-01→2026-10 | 0 |
| Dissolved oxygen | mmol m⁻³ | 407 | 100.0 | 100.0 | 100.0–100.0 | 100.0–100.0 | 1993-01→2026-11 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 17.8 PSU | 17.7 PSU | 17.7 PSU | 17.8 PSU |
| Water temperature | 8.89 °C | 10.8 °C | 24.1 °C | 19.6 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 1 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Turbidity gap:** No modelled turbidity proxy or in-situ turbidity sensor available for this port.
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
