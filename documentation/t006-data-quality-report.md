# T-006 Data Quality, Missing-Data & Anomaly Report

**Project:** European Port Water Intelligence Atlas (Pillar 1 — BWMS Intelligence Hub)  
**Task:** T-006 — Data cleaning, harmonisation, QC & analytical dataset generation  
**Generated:** 2026-12-12T05:04:26Z  
**Reproducible script:** `projects/european_port_atlas/scripts/t006_process.py`  
**Validation notebook:** `projects/european_port_atlas/notebooks/t006_methodology_and_validation.ipynb`

---

## 1. Executive Summary & Outputs

All 92 Copernicus Marine (CMEMS) modelled files and all 1,294 EMODnet Physics in-situ NetCDF files retrieved in T-005 were parsed with **0 file skips** (`n_modelled_skips = 0`, `n_observed_skips = 0`).

| Deliverable | Rows | Size | Scope |
|---|---:|---:|---|
| `data/processed/monthly_observations.csv` | **59,836** | 16.4 MB | `41,228` MODELLED (`1987-01`→`2026-11`) + `18,608` OBSERVED (`2005-01`→`2026-12`) |
| `data/processed/port_environmental_summary.csv` | **299** | — | Port × channel × depth_layer × standard_variable × unit (`mean`, `median`, `p05`, `p95`, `min`, `max`, `std`, `mean_excl_outliers`) |
| `data/processed/seasonal_profiles.csv` | **927** | — | DJF / MAM / JJA / SON seasonal climatology per port × channel × depth_layer × variable × unit |
| `data/processed/t006_run_stats.json` | — | — | Structured QC, spatial-filter, unit and anomaly audit record |

**Strict channel separation:** Every row carries `channel ∈ {MODELLED, OBSERVED}`. Modelled grid outputs and in-situ platform measurements are **never merged**, and every row retains exact coordinates (`latitude`, `longitude`) and `distance_from_port_km`.

---

## 2. Critical Defects Identified & Resolved During T-006

Seven bugs in the initial T-006 prototype were discovered via systematic inspection and fixed before final generation:

1. **Pandas 3.1.2 `ArrowStringArray.reshape` crash (100% observed channel failure):** Replaced string-period reshaping with pure NumPy `int32` `YYYYMM` keys and a direct lazy `h5py` reader (`LazyNc`), eliminating the crash and cutting full-corpus runtime to `380.1s` across 6 parallel workers.
2. **Silent loss of 8 Baltic & Hamburg ports in MODELLED channel:** Baltic/Hamburg CMEMS files store `thetao;so` jointly in one NetCDF file; splitting `;`-delimited variable lists recovered **+6,480 modelled rows** across `DE-HAM`, `PL-GDN`, `PL-GDY`, `FI-HEL`, `SE-STO`, `SE-GOT`, `NO-OSL`, and `DK-CPH` (bringing modelled salinity & temperature coverage to **30/30 ports**).
3. **Mid-ocean leakage from moving platforms:** 13 of 28 EMODnet platforms are mobile (drifting buoys, ships/FerryBoxes, gliders, Argo floats, Saildrones, CTD cruises) spanning up to `105°` latitude / `179°` longitude. Added per-timestamp Haversine spatial filtering (`≤ 60.0 km` from target port) plus bounding-box pre-skip: **`1,715,964` offshore timesteps and `97` off-port files were rejected** rather than attributed to European ports.
4. **Silent drop of `NaN`-depth coastal moorings & NetCDF4 `_nc4_non_coord_DEPTH`:** Preserved unknown sensor depths explicitly (`depth_layer = unspecified_depth`, saving 12 coastal stations including Rotterdam, Bremerhaven, Barcelona/Tarragona `OBSEA`, Genoa, Trieste, Stockholm) and read 2-D NetCDF4 depths from `_nc4_non_coord_DEPTH` while excluding `_nc4_*` internals. Separated deep profiles (`> 15 m`) into `subsurface_gt15m` and binned depths to `1.0 m` so 10 cm glider profiles never flood surface summaries.
5. **Multi-port attribution (`platform:OBSEA`):** Previously attributed only to `ES-BCN`; now properly attributed to both `ES-BCN` (39.32 km) and `ES-TAR` (45.28 km) with port-specific distances.
6. **Variable mislabelling & unit harmonisation:** Corrected `LGH4` (`par_irradiance`, µmol/(m²·s), previously mislabelled as turbidity backscatter), `PRES` (`sea_water_pressure`, dbar), `ATMS` (`air_pressure`, hPa), and `SINC` (`shortwave_radiation`, W/m²). Harmonised identical unit labels (`1e-3`/`0.001`→`psu`, `degrees_C`/`degree_Celsius`→`degC`, `mmole/m3`/`mmol.m-3`→`mmol m-3`, `ntu`→`NTU`, `hectopascal`→`hPa`) while preserving exact raw `unit_source`. Non-identical dissolved oxygen units (`ml/l`, `mmol m-3`, `umole/kg`) are kept strictly separate.
7. **EMODnet QC flag policy & denormal artefacts:** Accepted SeaDataNet QC flags `1, 2, 5, 6`; retained unassessed `QC = 0` values (`2,273,449` raw samples, explicitly labelled `qc0_unassessed=<n>`, recovering Helsinki `70B3D5705000DFED` and full `OBSEA` coverage); rejected flags `3, 4, 7, 8, 9` plus IEEE-754 subnormal bit artefacts (`|v| < 1e-30` and `v ≠ 0`, total `1,441,408` raw rejections).

---

## 3. Spatial Filtering Audit (Moving Platforms, Radius ≤ 60.0 km)

| Port | Platform | Type | Files OK | BBox Skipped | In-Radius Timesteps (≤60 km) | Out-of-Radius Filtered (>60 km) | Monthly Rows Emitted |
|---|---|---|---:|---:|---:|---:|---:|
| `ES-TAR` | `EAKF` (SARMIENTO DE GAMBOA) | CTD Profiles | 25 | 17 | 22,240 | 1,021,319 | 21 |
| `SE-STO` | `SiljaSerenade` (Silja Serenade) | Ferrybox/Ship | 17 | 0 | 32,250 | 466,414 | 44 |
| `BE-ANR` | `PBZV` (Zirfaea) | Ferrybox/Ship | 35 | 13 | 0 | 201,825 | 0 |
| `IT-TRS` | `1801573` (Saildrone sd-1053) | Saildrone | 10 | 9 | 5,830 | 17,877 | 14 |
| `RO-CTN` | `EUXRoCB02` (EUXRoCB01) | Mooring | 4 | 0 | 5,846 | 2,454 | 120 |
| `ES-BIL` | `62946` (DRIFTER-DAVIS SHOM) | Drifting Buoys | 7 | 1 | 1,474 | 1,501 | 18 |
| `ES-TAR` | `61791` (SVP GPS 99710) | Drifting Buoys | 24 | 0 | 30,612 | 1,398 | 52 |
| `IT-GEN` | `FAJ7648` (MALIZIA 3 - SEAEXPLORER) | Ferrybox/Ship | 5 | 2 | 20 | 1,069 | 9 |
| `ES-BCN` | `51684` (Drifting Buoy) | Drifting Buoys | 3 | 1 | 4 | 678 | 1 |
| `ES-BIL` | `8901016` (Sea072) | Gliders | 7 | 0 | 487 | 434 | 11,955 |
| `ES-BCN` | `6102705` (Drifting Buoy) | ADCP | 9 | 6 | 200 | 411 | 5 |
| `ES-VLC` | `6102696` (Drifting Buoy) | ADCP | 9 | 1 | 3,458 | 358 | 10 |
| `PT-LIS` | `4400878` (SVP_PACIFIC-GYRE) | Drifting Buoys | 27 | 26 | 34 | 158 | 1 |
| `PL-GDN` | `1902683` (1902683) | Argo/Profiler | 10 | 7 | 1 | 68 | 3 |
| `DE-BRE` | `6400760` (PAWS) | Drifting Buoys | 15 | 14 | 11 | 0 | 1 |

*Note:* `PBZV` (*Zirfaea*, assigned to `BE-ANR`) had **0** timestamps within 60 km of Antwerp across all 35 files (`201,825` timestamps > 60 km, closest ~305 km) and therefore legitimately produced `0` observed rows for Antwerp.

---

## 4. Missing-Data & Coverage Matrix (All 30 European Ports)

- **Modelled coverage:** **30/30 ports** have monthly surface salinity (`psu`), temperature (`degC`), and dissolved oxygen (`mmol m-3`). Optical turbidity proxies exist only in **10/30 ports** (`turbidity_proxy_attn` in 7 NWS ports; `turbidity_proxy_kd` in 3 IBI ports) — **zero** modelled turbidity variable exists in Baltic, Mediterranean, or Black Sea CMEMS products.
- **Observed coverage:** **16/30 ports** have in-situ records after the 60 km spatial filter (`13` ports with core BWMS temperature, `11` salinity, `5` turbidity [`DE-BRE`, `ES-BCN`, `ES-TAR`, `RO-CTN`, `SE-GOT`], `3` dissolved oxygen [`SE-GOT`, `RO-CTN`, `PL-GDN`], `3` pH). **14/30 ports** have **zero** in-situ records within 60 km and rely strictly on the modelled channel (explicitly reported as missing in observed channel, never imputed).

| Port ID | Port | Country | Modelled Variables (30/30) | Modelled Grid Dist (km) | Observed Core BWMS Variables | Observed Monthly Rows |
|---|---|---|---|---:|---|---:|
| `NL-ROT` | Rotterdam | Netherlands | dissolved_oxygen, salinity, temperature, turbidity_proxy_attn | 23.6 | salinity, temperature | 466 |
| `BE-ANR` | Antwerp | Belgium | dissolved_oxygen, salinity, temperature, turbidity_proxy_attn | 70.5 | *(none)* | 0 |
| `DE-HAM` | Hamburg | Germany | dissolved_oxygen, salinity, temperature | 24.3 | *(none)* | 0 |
| `DE-BRE` | Bremen | Germany | dissolved_oxygen, salinity, temperature, turbidity_proxy_attn | 7.4 | ph, salinity, temperature, turbidity | 1,018 |
| `FR-LHV` | Le Havre | France | dissolved_oxygen, salinity, temperature, turbidity_proxy_attn | 3.3 | *(none)* | 80 |
| `FR-MRS` | Marseille | France | dissolved_oxygen, salinity, temperature | 3.3 | *(none)* | 0 |
| `ES-BCN` | Barcelona | Spain | dissolved_oxygen, salinity, temperature | 3.5 | conductivity, ph, salinity, temperature, turbidity | 1,298 |
| `ES-VLC` | Valencia | Spain | dissolved_oxygen, salinity, temperature | 2.6 | temperature | 10 |
| `ES-BIL` | Bilbao | Spain | dissolved_oxygen, salinity, temperature, turbidity_proxy_kd | 4.8 | conductivity, salinity, temperature | 11,973 |
| `ES-ALG` | Algeciras | Spain | dissolved_oxygen, salinity, temperature | 2.8 | *(none)* | 0 |
| `ES-TAR` | Tarragona | Spain | dissolved_oxygen, salinity, temperature | 4.2 | conductivity, ph, salinity, temperature, turbidity | 1,365 |
| `IT-GEN` | Genoa | Italy | dissolved_oxygen, salinity, temperature | 2.5 | salinity, temperature | 51 |
| `IT-TRS` | Trieste | Italy | dissolved_oxygen, salinity, temperature | 4.5 | conductivity, salinity, temperature | 295 |
| `IT-VCE` | Venice | Italy | dissolved_oxygen, salinity, temperature | 6.8 | *(none)* | 0 |
| `GR-PIR` | Piraeus | Greece | dissolved_oxygen, salinity, temperature | 5.2 | *(none)* | 0 |
| `GR-SKG` | Thessaloniki | Greece | dissolved_oxygen, salinity, temperature | 20.6 | *(none)* | 0 |
| `TR-IST` | Istanbul | Turkey | dissolved_oxygen, salinity, temperature | 25.1 | *(none)* | 0 |
| `RO-CTN` | Constanta | Romania | dissolved_oxygen, salinity, temperature | 2.8 | conductivity, dissolved_oxygen, salinity, temperature, turbidity | 120 |
| `PL-GDN` | Gdansk | Poland | dissolved_oxygen, salinity, temperature | 2.9 | dissolved_oxygen | 3 |
| `PL-GDY` | Gdynia | Poland | dissolved_oxygen, salinity, temperature | 0.9 | *(none)* | 0 |
| `FI-HEL` | Helsinki | Finland | dissolved_oxygen, salinity, temperature | 1.4 | temperature | 22 |
| `SE-STO` | Stockholm | Sweden | dissolved_oxygen, salinity, temperature | 0.8 | salinity, temperature | 174 |
| `SE-GOT` | Gothenburg | Sweden | dissolved_oxygen, salinity, temperature | 5.7 | dissolved_oxygen, salinity, temperature, turbidity | 829 |
| `NO-OSL` | Oslo | Norway | dissolved_oxygen, salinity, temperature | 1.3 | *(none)* | 0 |
| `DK-CPH` | Copenhagen | Denmark | dissolved_oxygen, salinity, temperature | 4.5 | salinity, temperature | 903 |
| `PT-LIS` | Lisbon | Portugal | dissolved_oxygen, salinity, temperature, turbidity_proxy_kd | 11.6 | *(none)* | 1 |
| `PT-SIN` | Sines | Portugal | dissolved_oxygen, salinity, temperature, turbidity_proxy_kd | 2.0 | *(none)* | 0 |
| `IE-DUB` | Dublin | Ireland | dissolved_oxygen, salinity, temperature, turbidity_proxy_attn | 6.6 | *(none)* | 0 |
| `IE-CORK` | Cork | Ireland | dissolved_oxygen, salinity, temperature, turbidity_proxy_attn | 6.3 | *(none)* | 0 |
| `GB-SOU` | Southampton | United Kingdom | dissolved_oxygen, salinity, temperature, turbidity_proxy_attn | 27.8 | *(none)* | 0 |

---

## 5. Anomaly Flagging & Quantitative Impact

Anomalies are **flagged, never deleted**, using a two-stage rule:
- **Stage A (Physical bounds, any `n`):** `salinity ∈ [0, 45] psu`, `temperature ∈ [-2.5, 40] degC`, `turbidity ∈ [0, 4000] NTU`, `ph ∈ [5, 10]`, `dissolved_oxygen ∈ [0, 800] mmol m-3` (`[0, 18] ml/l`).
- **Stage B (Statistical 3× IQR, `n ≥ 8`):** computed strictly within each `channel × port_id × standard_variable × unit × depth_layer` group so naturally brackish Baltic/estuarine ports are never flagged against oceanic seawater.

**Totals:** `59,252` `ok` · **`583` `outlier_iqr3`** · **`1` `physical_bound_exceeded`**.

### Key Sensor & Data Caveats Requiring Attention in T-007 / T-008
1. **Constanta (`RO-CTN`, `EUXRoCB02`) turbidity spike:** October 2026 (`unspecified_depth`) recorded `28,317,560 NTU` (`physical_bound_exceeded`). Excluding this single flagged row lowers the mean from `14,158,793 NTU` to **`25.46 NTU`**, consistent with the surface sensor (`31.78 NTU`). Downstream maps/charts MUST display `value_mean_excl_outliers` or filter `anomaly_flag == "ok"`.
2. **Constanta (`RO-CTN`, `EUXRoCB02`) dissolved oxygen:** All 4 monthly rows (`478` raw samples) read exact `0.000 mmol m-3` — consistent with an uncalibrated/offline oxygen channel rather than persistent surface anoxia. Flag in port profile text for `RO-CTN`.
3. **Hamburg (`DE-HAM`) & Stockholm (`SE-STO`) modelled salinity:** Very low modelled salinity (`~0.01–0.20 psu`, freshwater/estuarine grid cells) causes tight IQR fences (`37` and `59` brackish-inflow months flagged `outlier_iqr3`, shifting mean by `0.106 psu` and `0.003 psu` respectively). These represent genuine estuarine salinity pulses, not sensor faults.
4. **Bilbao (`ES-BIL`) glider (`8901016`):** Contributed `11,955` depth-binned rows (`10,120+` in `subsurface_gt15m`). Always filter `depth_layer != "subsurface_gt15m"` when reporting BWMS ballast-intake (surface) water statistics.

### Largest Anomaly Impacts (Top 20 Groups by `|Δ Mean|`)

| Channel | Port | Depth Layer | Variable | Unit | n_obs | Flagged | Mean (all) | Mean (excl. flagged) | |Δ Mean| |
|---|---|---|---|---|---:|---:|---:|---:|---:|
| OBSERVED | `RO-CTN` | `unspecified_depth` | `turbidity` | `NTU` | 2 | 1 | 14158794.389 | 25.455 | 14158768.933 |
| OBSERVED | `SE-GOT` | `surface_le15m` | `wind_direction` | `degree` | 21 | 1 | 177.755 | 181.606 | 3.851 |
| OBSERVED | `ES-BCN` | `unspecified_depth` | `sea_water_pressure` | `dbar` | 143 | 12 | 18.189 | 19.683 | 1.494 |
| OBSERVED | `ES-TAR` | `unspecified_depth` | `sea_water_pressure` | `dbar` | 143 | 12 | 18.189 | 19.683 | 1.494 |
| OBSERVED | `SE-GOT` | `surface_le15m` | `turbidity` | `NTU` | 21 | 1 | 2.006 | 0.993 | 1.013 |
| OBSERVED | `ES-BCN` | `unspecified_depth` | `air_pressure` | `hPa` | 12 | 1 | 1018.617 | 1017.836 | 0.781 |
| OBSERVED | `ES-TAR` | `unspecified_depth` | `air_pressure` | `hPa` | 12 | 1 | 1018.617 | 1017.836 | 0.781 |
| OBSERVED | `ES-BCN` | `unspecified_depth` | `wave_spread` | `degree` | 41 | 1 | 45.450 | 44.688 | 0.762 |
| OBSERVED | `ES-TAR` | `unspecified_depth` | `wave_spread` | `degree` | 41 | 1 | 45.450 | 44.688 | 0.762 |
| OBSERVED | `IT-GEN` | `unspecified_depth` | `wind_speed` | `m/s` | 15 | 1 | 3.637 | 3.075 | 0.562 |
| OBSERVED | `DE-BRE` | `unspecified_depth` | `turbidity` | `NTU` | 149 | 1 | 18.378 | 17.957 | 0.420 |
| OBSERVED | `DE-BRE` | `unspecified_depth` | `oxygen_saturation` | `%` | 171 | 1 | 83.227 | 83.041 | 0.186 |
| MODELLED | `PT-LIS` | `surface_le15m` | `salinity` | `psu` | 403 | 9 | 31.758 | 31.937 | 0.179 |
| OBSERVED | `ES-TAR` | `unspecified_depth` | `conductivity` | `S/m` | 146 | 4 | 4.706 | 4.838 | 0.131 |
| OBSERVED | `IT-TRS` | `unspecified_depth` | `wind_speed` | `m/s` | 57 | 3 | 3.571 | 3.699 | 0.127 |
| MODELLED | `DE-HAM` | `surface_le15m` | `salinity` | `psu` | 405 | 37 | 0.201 | 0.095 | 0.106 |
| OBSERVED | `IT-TRS` | `unspecified_depth` | `gust_speed` | `m/s` | 56 | 1 | 5.632 | 5.527 | 0.105 |
| OBSERVED | `ES-BCN` | `unspecified_depth` | `salinity` | `psu` | 142 | 8 | 37.776 | 37.863 | 0.088 |
| OBSERVED | `ES-TAR` | `unspecified_depth` | `salinity` | `psu` | 146 | 8 | 37.775 | 37.860 | 0.085 |
| OBSERVED | `ES-BCN` | `unspecified_depth` | `max_wave_height` | `m` | 41 | 1 | 0.986 | 0.940 | 0.046 |
