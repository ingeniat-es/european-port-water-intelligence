# Port Environmental Profile — Venice (`IT-VCE`)

**Country:** Italy · **Coordinates:** `45.438457, 12.312019` · **Port type:** port

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 6.8 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 479 | 35.3 | 35.4 | 34.1–36.5 | 31.9–37.6 | 1987-01→2026-11 | 0 |
| Water temperature | °C | 479 | 16.7 | 16.0 | 7.16–27.2 | 5.33–29.3 | 1987-01→2026-11 | 0 |
| Dissolved oxygen | mmol m⁻³ | 332 | 259.7 | 259.2 | 221.6–301.3 | 215.4–322.6 | 1999-01→2026-08 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 35.4 PSU | 35.3 PSU | 35.3 PSU | 35.5 PSU |
| Water temperature | 8.48 °C | 13.9 °C | 25.6 °C | 18.7 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Turbidity gap:** No modelled turbidity proxy or in-situ turbidity sensor available for this port.
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
