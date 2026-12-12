# Port Environmental Profile — Southampton (`GB-SOU`)

**Country:** United Kingdom · **Coordinates:** `50.896500, -1.396800` · **Port type:** seaport

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 27.8 km from port (offshore (>25 km from port)). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 405 | 34.9 | 34.9 | 34.5–35.2 | 34.2–35.4 | 1993-01→2026-09 | 0 |
| Water temperature | °C | 405 | 12.5 | 12.4 | 6.90–18.5 | 5.19–20.8 | 1993-01→2026-09 | 0 |
| Turbidity proxy (attenuation) | m⁻¹ | 405 | 0.23 | 0.23 | 0.18–0.25 | 0.17–0.32 | 1993-01→2026-09 | 0 |
| Dissolved oxygen | mmol m⁻³ | 405 | 255.6 | 257.2 | 224.4–287.2 | 218.6–302.9 | 1993-01→2026-09 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 34.7 PSU | 34.8 PSU | 35.0 PSU | 35.0 PSU |
| Water temperature | 8.36 °C | 9.72 °C | 16.9 °C | 15.3 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 0 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
