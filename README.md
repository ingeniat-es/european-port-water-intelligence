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
