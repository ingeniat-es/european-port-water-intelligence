# Data Dictionary — European Port Water Intelligence Atlas (v1.0)

All derived datasets strictly separate **MODELLED** (Copernicus Marine regional surface reanalyses at nearest wet grid cell) and **OBSERVED** (EMODnet Physics in-situ platforms filtered per timestamp to `<= 60.0 km` from target port coordinates). Channels are **never merged**.

## 1. `monthly_observations.csv` (`59,836` rows: `41,228` MODELLED + `18,608` OBSERVED)

| Column | Type | Description |
|---|---|---|
| `port_id` | string | UN/LOCODE-style port identifier (30 European ports, see `port_coordinates.csv`) |
| `port_name` | string | Port name |
| `country` | string | Country name |
| `channel` | enum | `MODELLED` (CMEMS) or `OBSERVED` (EMODnet Physics) — never merged |
| `dataset_id` | string | CMEMS dataset ID or EMODnet platform ID |
| `product_id` | string | Upstream product or service identifier |
| `platform_or_point` | string | Model grid coordinate (`grid:lat,lon`) or EMODnet platform code & name |
| `latitude`, `longitude` | float | Actual measurement / grid-point coordinates (WGS84 decimal degrees) |
| `distance_from_port_km` | float | Great-circle distance from measurement/grid location to port coordinates (km) |
| `depth_m` | float | Depth in metres (binned to 1 m for observed; `NaN` when coastal sensor depth unspecified) |
| `depth_layer` | enum | `surface_le15m` (`<= 15 m`), `unspecified_depth` (coastal `NaN`), or `subsurface_gt15m` (`> 15 m`, excluded from BWMS surface summaries) |
| `time` | date | Monthly timestamp (`YYYY-MM-01`) |
| `variable` | string | Raw upstream NetCDF variable code (`so`, `thetao`, `o2`, `attn`, `kd`, `PSAL`, `TEMP`, `TUR4`, `DOXY`, etc.) |
| `standard_variable` | string | Harmonised variable name (`salinity`, `temperature`, `dissolved_oxygen`, `turbidity`, `turbidity_proxy_attn`, `turbidity_proxy_kd`, `ph`, etc.) |
| `value` | float | Monthly mean value (never altered or imputed) |
| `unit` | string | Canonical unit label (`psu`, `degC`, `mmol m-3`, `NTU`, `m-1`, `hPa`, `1`, `ml/l`, `umole/kg`) |
| `unit_source` | string | Exact raw unit string from source NetCDF attribute |
| `qc_flag` | string | `raw` (modelled) or `monthly_agg_n=<n>[;qc0_unassessed=<k>]` (observed; SeaDataNet QC 1/2/5/6 accepted, QC=0 retained & explicitly tagged, QC 3/4/7/8/9 & IEEE subnormals rejected) |
| `value_min`, `value_max` | float | Monthly minimum and maximum of QC-accepted raw samples |
| `n_valid_raw`, `n_total_raw`, `n_qc_rejected_raw`, `n_qc0_unassessed_raw` | int | Raw sample accounting per monthly aggregate |
| `anomaly_flag` | enum | `ok`, `outlier_iqr3` (`3x IQR` within channel × port × variable × unit × depth_layer, `n >= 8`), or `physical_bound_exceeded` (hard oceanographic bounds, e.g. `RO-CTN` Oct 2026 `28.3M NTU` sensor glitch) |
| `month`, `season` | int / enum | Calendar month `1..12` and meteorological season (`DJF`, `MAM`, `JJA`, `SON`) |

## 2. `port_environmental_summary.csv` (`299` rows)
Grouped by `(port_id, port_name, country, channel, depth_layer, standard_variable, unit)`:
`n_obs`, `n_raw_samples`, `value_mean`, `value_median`, `value_p05`, `value_p95`, `value_min`, `value_max`, `value_std`, `depth_min_m`, `depth_max_m`, `distance_mean_km`, `time_start`, `time_end`, `n_outliers`, `n_qc_rejected_raw`, `n_qc0_unassessed_raw`, `value_mean_excl_outliers`.

## 3. `seasonal_profiles.csv` (`927` rows)
Same grouping plus `season` (`DJF`, `MAM`, `JJA`, `SON`): `n_obs`, `n_raw_samples`, `value_mean`, `value_median`, `value_p05`, `value_p95`, `value_std`, `value_min`, `value_max`.

## 4. `obs_vs_mod_consistency.csv` (`24` rows, `1,625` matched port-months)
Matched-month validation comparing surface/coastal `OBSERVED` vs `MODELLED` (`anomaly_flag == "ok"`) per `(port_id, variable)`: `matched_months`, `obs_mean`, `mod_mean`, `bias_obs_minus_mod`, `mae`, `rmse`, `pearson_r`.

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
