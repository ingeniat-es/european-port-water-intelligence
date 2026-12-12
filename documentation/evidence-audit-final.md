# Evidence Audit — Final Pass (T-009)

**Date:** 2026-12-12  
**Scope:** Complete Pillar 1 (*European Port Water Intelligence Atlas*) — T-002 survey, T-005 retrieval, T-006 harmonised datasets & QC report, T-007 map/dashboard/30 port profiles, T-008 final technical report, and repository security hygiene.

## Automated Verification Matrix (12/12 PASS)

| # | Verification Check | Result | Verified Evidence |
|---:|---|---|---|
| 1 | T-005 manifest integrity | **PASS** | 1978 rows, {'already_present': 1447, 'not_found': 414, 'ok': 92, 'index_error': 25} |
| 2 | Port coordinates & source register | **PASS** | 30 ports, 33 sources with URLs |
| 3 | Processed CSVs match t006_run_stats.json | **PASS** | monthly=59836, summary=299, seasonal=927 |
| 4 | Zero parse/aggregation skips across all files | **PASS** | modelled_skips=0, observed_skips=0, files_parsed=1294 |
| 5 | Channel separation, finite values & deduplication | **PASS** | channels=['MODELLED', 'OBSERVED'], NaNs=0, dups=0 |
| 6 | 30/30 modelled coverage (incl. recovered 8 Baltic/Hamburg ports) | **PASS** | salinity=30/30, temperature=30/30, dissolved_oxygen=30/30 |
| 7 | Observed spatial filter <= 60 km enforced | **PASS** | max_obs_dist=59.95 km, out_of_radius_filtered=1,715,964 |
| 8 | Independent recomputation of summary matches monthly CSV | **PASS** | 299/299 groups exact match, max |mean diff|=0.00e+00 |
| 9 | Physical-bound & IQR anomaly flagging verified | **PASS** | flags={'ok': 59252, 'outlier_iqr3': 583, 'physical_bound_exceeded': 1}, RO-CTN clean mean=25.46 NTU |
| 10 | Final Technical Report claims match computed CSVs | **PASS** | sal=0.02..39.00, temp=7.30..20.34, no_turb=16/30, matched_months=1625 |
| 11 | T-007 map, dashboard, 30 profiles & executed T-006 notebook verified | **PASS** | profiles=30, map_markers=30 (14 w/ core obs), dash=7534B, notebook_cells=8 |
| 12 | Zero secrets/credentials in git-tracked files | **PASS** | 0 matches |

## Verdict

**FINAL PASS (12/12).** Every figure in `publishing/european-port-water-intelligence/reports/technical-report.md`, `documentation/t006-data-quality-report.md`, `visualizations/{atlas_map,dashboard}.html`, and all 30 port profiles reproduces directly from the T-006 analytical CSVs and committed scripts, with strict MODELLED vs OBSERVED separation and zero credentials in tracked files.

## Gate Remaining

- **T-010 (External publication):** Blocked on explicit human approval per `shared/quality_control/data-quality-rules.md` Rule #5. No files have been pushed externally or published to `ingeniat.pro`.
