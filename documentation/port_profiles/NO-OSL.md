# Port Environmental Profile — Oslo (`NO-OSL`)

**Country:** Norway · **Coordinates:** `59.901723, 10.746517` · **Port type:** port

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 1.3 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 405 | 22.2 | 22.9 | 17.0–25.2 | 13.7–26.8 | 1993-01→2026-09 | 0 |
| Water temperature | °C | 405 | 8.64 | 7.58 | -0.45–19.0 | -1.42–21.2 | 1993-01→2026-09 | 0 |
| Dissolved oxygen | mmol m⁻³ | 405 | 309.9 | 310.0 | 268.1–353.3 | 254.7–411.5 | 1993-01→2026-09 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 23.6 PSU | 23.5 PSU | 19.8 PSU | 22.0 PSU |
| Water temperature | 1.71 °C | 5.27 °C | 17.7 °C | 9.88 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Turbidity gap:** No modelled turbidity proxy or in-situ turbidity sensor available for this port.
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
