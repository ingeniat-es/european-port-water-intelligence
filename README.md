# European Port Water Intelligence Atlas (30 Major European Ports)

**Live interactive atlas:** https://ingeniat.pro/european-port-water-intelligence-atlas/  
**BWMS Intelligence Hub:** https://ingeniat.pro/bwms-intelligence-hub/  
**Live D-1/D-2 BWM software:** https://bwms.ingeniat.eu/  
**Kaggle dataset:** https://www.kaggle.com/datasets/ingeniat/european-port-water-intelligence-atlas  
**Hugging Face dataset:** https://huggingface.co/datasets/ingeniat/european-port-water-intelligence-atlas  

Open, reproducible marine environmental baseline across **30 major European commercial ports** built for Ballast Water Management System (BWMS) engineering, System Design Limitation (SDL) screening and commissioning-risk analysis.

## Headline Findings (v1.0 — 12/12 Evidence Audit PASS)

- **Two channels kept strictly separate:** **41,228** Copernicus Marine modelled surface monthly rows (30/30 ports, 1987–2026, `0` skips) alongside **18,608** EMODnet Physics in-situ platform monthly rows (16 ports, 27 platforms, 1,294/1,294 NetCDF files, `0` skips, filtered per timestamp to `<= 60 km` from port coordinates — rejecting `1,715,964` offshore timesteps).
- **European BWMS operating envelope (modelled surface):** port-mean salinity spans **`0.02–39.00 PSU`** (monthly extremes `0.01–39.70 PSU`); port-mean temperature spans **`7.30–20.34 °C`** (monthly extremes `-1.42–29.34 °C`).
- **Observed vs Modelled validation (`1,625` matched port-months):**
  - **Temperature:** high agreement across Europe (`Pearson r = 0.87–0.996`, typical MAE `0.59–1.56 °C`).
  - **Salinity:** agrees within `< 0.6 PSU` on open coasts (`ES-BCN`, `ES-TAR`, `ES-BIL`, `DK-CPH`), but diverges by **`5–20 PSU` at estuarine / river-mouth ports** (`NL-ROT` `-8.42 PSU`, `RO-CTN` `-10.22 PSU`, `SE-GOT` `+19.77 PSU`, `SE-STO` `+5.28 PSU`), demonstrating why coarse regional model grid cells cannot substitute for inside-harbour salinity measurements.
- **Honest turbidity gap:** **16 of 30 ports** lack turbidity data in both channels (10 ports have modelled optical proxies `attn`/`kd`, 5 have in-situ `NTU`, `DE-BRE` has both). Missing values are reported honestly as gaps, never imputed.

## Repository Contents

- `data/` — harmonised CSV datasets (`monthly_observations.csv.gz`, `port_environmental_summary.csv`, `seasonal_profiles.csv`, `obs_vs_mod_consistency.csv`, `port_coordinates.csv`, `t005_retrieval_manifest.csv`, `source_register.csv`, `CHECKSUMS.sha256`)
- `scripts/` — complete reproducible Python pipeline (`t002_*`, `t005_*`, `t006_process.py`, `t007_build_visualizations.py`)
- `notebooks/` — executed validation notebook (`t006_methodology_and_validation.ipynb`)
- `reports/` — final technical report (`technical-report.md`)
- `documentation/` — data quality & anomaly report (`t006-data-quality-report.md`), retrieval report, final 12/12 evidence audit (`evidence-audit-final.md`), and 30 individual port profiles (`port_profiles/*.md`)
- `app/` — standalone interactive Leaflet map (`atlas_map.html`) and 30-port dashboard (`dashboard.html`)
- `DATA_DICTIONARY.md` — full column-by-column schema and QC/anomaly flag definitions

## Attribution & Licence

- Code: **MIT** · Derived datasets & documentation: **CC BY 4.0** (see `LICENSE`).
- Generated using E.U. Copernicus Marine Service Information (`data.marine.copernicus.eu`) and EMODnet Physics (`emodnet.ec.europa.eu/en/physics`, CC BY 4.0). Neither provider endorses this derived work.

## Verified Upstream Source DOIs

All DOIs below were extracted from retrieved NetCDF metadata and the live Copernicus Marine STAC catalogue and verified via `doi.org` (DataCite / Crossref):

### Copernicus Marine Service (CMEMS) Regional Reanalyses (10 Products)

| Basin | Product ID | Official Dataset DOI | Associated Paper / Legacy DOI |
|---|---|---|---|
| Baltic Sea (8 ports) | `BALTICSEA_MULTIYEAR_PHY_003_011` | https://doi.org/10.48670/moi-00013 | — |
| Baltic Sea (8 ports) | `BALTICSEA_MULTIYEAR_BGC_003_012` | https://doi.org/10.48670/moi-00012 | — |
| North West Shelf (7 ports) | `NWSHELF_MULTIYEAR_PHY_004_009` | https://doi.org/10.48670/moi-00059 | — |
| North West Shelf (7 ports) | `NWSHELF_MULTIYEAR_BGC_004_011` | https://doi.org/10.48670/moi-00058 | https://doi.org/10.1002/2017JC013490 |
| Iberia–Biscay–Ireland (3 ports) | `IBI_MULTIYEAR_PHY_005_002` | https://doi.org/10.48670/moi-00029 | — |
| Iberia–Biscay–Ireland (3 ports) | `IBI_MULTIYEAR_BGC_005_003` | https://doi.org/10.48670/moi-00028 | https://doi.org/10.1016/j.jmarsys.2016.02.007 |
| Mediterranean Sea (10 ports) | `MEDSEA_MULTIYEAR_PHY_006_004` | https://doi.org/10.48670/mds-00375 | https://doi.org/10.25423/CMCC/MEDSEA_MULTIYEAR_PHY_006_004_E3R1 · https://doi.org/10.3389/feart.2021.702285 |
| Mediterranean Sea (10 ports) | `MEDSEA_MULTIYEAR_BGC_006_008` | https://doi.org/10.25423/CMCC/MEDSEA_MULTIYEAR_BGC_006_008_MEDBFM3I | https://doi.org/10.25423/CMCC/MEDSEA_MULTIYEAR_BGC_006_008_MEDBFM3 · https://doi.org/10.3389/fmars.2021.741486 |
| Black Sea (2 ports) | `BLKSEA_MULTIYEAR_PHY_007_004` | https://doi.org/10.48670/mds-00356 | — |
| Black Sea (2 ports) | `BLKSEA_MULTIYEAR_BGC_007_005` | https://doi.org/10.48670/mds-00372 | https://doi.org/10.25423/CMCC/BLKSEA_REANALYSIS_BIO_007_005_BAMHBI |

### EMODnet Physics & In-Situ Reference DOIs

| DOI | Publisher / Scope |
|---|---|
| https://doi.org/10.17882/42182 | SEANOE / Argo GDAC — Argo float data & metadata (`7900491`, `1902683`) |
| https://doi.org/10.13155/59938 | Copernicus Marine In Situ TAC — NetCDF Format Manual (`8901016`, `FAJ7648`) |
| https://doi.org/10.13155/43494 | Copernicus Marine In Situ TAC — Product User Manual (`INSITU_GLO_PHYBGCWAV_DISCRETE_MYNRT_013_030`) |
| https://doi.org/10.13155/53381 | Copernicus Marine In Situ TAC — Physical Parameters List |
| https://doi.org/10.13155/40846 | Copernicus Marine In Situ TAC — System Requirements Document (SRD) |
| https://doi.org/10.13155/36230 | Coriolis Data Centre — Near Real-Time Quality Control Recommendations |
| https://doi.org/10.25607/OBP-133 | IMOS / Ocean Best Practices — Glider QA/QC Manual (`8901016`) |
| https://doi.org/10.25607/OBP-1443 | UNESCO-IOC / Ocean Best Practices — Sea Level Measurement Manual (`Kobenhavn`, `E4BronSodertalje`) |

*Coastal mooring/buoy stations retrieved via EMODnet Physics carry no individual DOI in their NetCDF metadata and are attributed to EMODnet Physics (`https://emodnet.ec.europa.eu/en/physics`, CC BY 4.0). Port coordinates derive from Wikidata (CC0 1.0).*
