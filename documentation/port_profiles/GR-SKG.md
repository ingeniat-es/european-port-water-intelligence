# Port Environmental Profile — Thessaloniki (`GR-SKG`)

**Country:** Greece · **Coordinates:** `40.636000, 22.922000` · **Port type:** container terminal

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 20.6 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 479 | 37.1 | 37.1 | 36.5–37.7 | 34.9–38.3 | 1987-01→2026-11 | 1 |
| Water temperature | °C | 479 | 18.8 | 18.2 | 11.5–27.2 | 10.4–29.1 | 1987-01→2026-11 | 0 |
| Dissolved oxygen | mmol m⁻³ | 332 | 249.6 | 248.7 | 223.9–278.7 | 216.3–293.3 | 1999-01→2026-08 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 37.1 PSU | 36.8 PSU | 37.3 PSU | 37.1 PSU |
| Water temperature | 13.1 °C | 15.1 °C | 25.5 °C | 21.7 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 1 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Turbidity gap:** No modelled turbidity proxy or in-situ turbidity sensor available for this port.
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
