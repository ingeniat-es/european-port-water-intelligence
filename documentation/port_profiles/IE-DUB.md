# Port Environmental Profile — Dublin (`IE-DUB`)

**Country:** Ireland · **Coordinates:** `53.346090, -6.208310` · **Port type:** seaport

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 6.6 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 405 | 34.3 | 34.2 | 33.9–34.6 | 33.8–34.9 | 1993-01→2026-09 | 0 |
| Water temperature | °C | 405 | 11.3 | 11.2 | 6.50–16.2 | 5.38–17.7 | 1993-01→2026-09 | 0 |
| Turbidity proxy (attenuation) | m⁻¹ | 405 | 0.26 | 0.26 | 0.23–0.30 | 0.22–0.38 | 1993-01→2026-09 | 9 |
| Dissolved oxygen | mmol m⁻³ | 405 | 266.4 | 266.6 | 237.9–307.8 | 233.1–341.1 | 1993-01→2026-09 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 34.3 PSU | 34.2 PSU | 34.2 PSU | 34.2 PSU |
| Water temperature | 7.60 °C | 9.22 °C | 15.2 °C | 13.1 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 9 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
