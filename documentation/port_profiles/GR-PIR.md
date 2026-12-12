# Port Environmental Profile — Piraeus (`GR-PIR`)

**Country:** Greece · **Coordinates:** `37.941896, 23.636127` · **Port type:** seaport

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 5.2 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 479 | 39.0 | 39.0 | 38.5–39.5 | 37.9–39.7 | 1987-01→2026-11 | 0 |
| Water temperature | °C | 479 | 20.3 | 19.7 | 14.1–27.0 | 13.3–28.5 | 1987-01→2026-11 | 0 |
| Dissolved oxygen | mmol m⁻³ | 332 | 228.4 | 227.4 | 213.6–246.2 | 210.1–249.7 | 1999-01→2026-08 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 38.9 PSU | 39.0 PSU | 39.0 PSU | 39.1 PSU |
| Water temperature | 16.1 °C | 16.5 °C | 25.3 °C | 23.4 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Turbidity gap:** No modelled turbidity proxy or in-situ turbidity sensor available for this port.
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
