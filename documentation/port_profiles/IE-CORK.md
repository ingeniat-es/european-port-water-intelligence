# Port Environmental Profile — Cork (`IE-CORK`)

**Country:** Ireland · **Coordinates:** `51.850000, -8.266670` · **Port type:** port

## 1. Modelled Environmental Baseline (Copernicus Marine, Surface)

*modelled at grid point 6.3 km from port (near-port). Modelled grid outputs are not in-port measurements.*

| Parameter | Unit | Months (n) | Mean (clean) | Median | P05–P95 | Min–Max | Period | Flagged |
|---|---|---:|---:|---:|---|---|---|---:|
| Salinity | PSU | 405 | 34.9 | 34.9 | 34.6–35.1 | 34.3–35.3 | 1993-01→2026-09 | 0 |
| Water temperature | °C | 405 | 11.8 | 11.7 | 7.90–16.3 | 6.90–18.8 | 1993-01→2026-09 | 0 |
| Turbidity proxy (attenuation) | m⁻¹ | 405 | 0.19 | 0.19 | 0.14–0.23 | 0.13–0.29 | 1993-01→2026-09 | 5 |
| Dissolved oxygen | mmol m⁻³ | 405 | 265.8 | 264.0 | 236.5–300.5 | 224.6–336.0 | 1993-01→2026-09 | 0 |

### Seasonal Climatology (Modelled Surface)

| Parameter | DJF (Winter) | MAM (Spring) | JJA (Summer) | SON (Autumn) |
|---|---:|---:|---:|---:|
| Salinity | 34.9 PSU | 34.9 PSU | 34.8 PSU | 34.9 PSU |
| Water temperature | 8.84 °C | 10.1 °C | 15.0 °C | 13.4 °C |

## 2. In-Situ Observed Measurements (EMODnet Physics, ≤60 km)

No core BWMS in-situ observations (`salinity`, `temperature`, `turbidity`, `dissolved_oxygen`, `ph`) were available within 60 km of this port in the T-005 EMODnet retrieval. Reported honestly as missing — never imputed.

## 3. Data Quality & Caveats

- **Modelled anomalies flagged:** 5 (3× IQR within port × parameter; flagged, not removed)
- **Observed anomalies flagged:** 0 (physical bounds + 3× IQR within port × parameter × depth layer)
- **Channel rule:** Modelled and observed channels are kept strictly separate; model grid points are offshore/near-port proxies, not inside-basin measurements.

**Sources:** Copernicus Marine regional reanalysis (SR-015…SR-023) · **Updated:** 2026-12-12 · **Scripts:** `scripts/t006_process.py`, `scripts/t007_build_visualizations.py`
