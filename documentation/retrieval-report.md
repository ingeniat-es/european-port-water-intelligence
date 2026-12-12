# T-005 Retrieval Report — European Port Water Intelligence Atlas

**Task:** T-005 — Bulk environmental data retrieval
**Executed:** 2026-12-11/12 by `data-researcher` child agent (run 5c316472); final documentation completed by Research Director after provider 429 interruptions.
**Scripts:** `scripts/t005_retrieve_cmemes.py`, `scripts/t005_retrieve_emodnet.py`, `scripts/t005_build_manifest.py`, `scripts/t005_update_source_register.py` (all reproducible).
**Manifest:** `data/reference/t005_retrieval_manifest.csv` (1978 rows; modelled rows also in `t005_modelled_manifest.csv`; EMODnet provenance in `t005_emodnet_provenance.csv`).

## Totals

| Channel | Rows | OK / present | Failed | Bytes |
|---|---|---|---|---|
| Modelled (Copernicus Marine, monthly means 1993→present, surface) | 92 | 92 | 0 | ~331 MB |
| Observed (EMODnet platform measurement files) | 1886 | 1447 | 439 (414 `not_found`, 25 `index_error`) | ~7.18 GB |
| **Total** | **1978** | | | **~8.39 GB** |

All 30 ports have modelled coverage (salinity + temperature everywhere; `o2` at all 30; turbidity proxies `attn`/`kd` only in NWS/IBI basins). Observed data is strong at 17 ports (≥10 files), weak or zero at 13 (Dublin, Cork, Southampton, Marseille, Piraeus, Thessaloniki, Venice, Sines, Istanbul, Oslo, Gdynia, Hamburg, Algeciras — consistent with the T-002 survey verdicts).

## Per-port summary (modelled rows / observed OK / observed failed)

See `t005_retrieval_manifest.csv` for the full 1978-row detail; the manifest summary JSON is at `data/reference/t005_manifest_summary.json`.

## Failures and honest limitations

1. **414 `not_found`** EMODnet file URLs — index listed files whose download endpoints 404 (mostly `er3webapps.emodnet-physics.eu/erddap/file/...`). Not retried beyond budget; recorded per row with source URL. No values invented.
2. **25 `index_error`** — platform file-index queries failed.
3. **Byte budget (6 GB per channel) stopped some retrieval** — e.g. Copenhagen (77 fails), Gothenburg (117 fails), Gdynia truncation. Re-run with raised budget if needed.
4. **Model grid points are not in-port measurements** — distance metadata is mandatory in the manifest (`distance_from_port_km`); observed and modelled channels are kept strictly separate.
5. **Turbidity:** no turbidity variable exists in Baltic/Med/Black Sea regional products; only `attn` (NWS) and `kd` (IBI) proxies, to be labelled as proxies.

## Data hygiene

- Raw data lives under `data/raw/t005/` (gitignored; ~7 GB EMODnet + 316 MB CMEMS).
- Copernicus credentials were read from `the local Copernicus Marine credentials file (outside repo)` (chmod 600, outside repo); never printed or copied into project files.
- CMEMS time coverage note: some products end 2025-09/2025-11 (dataset version 202511); retrieval end date 2026-12-31 was clipped automatically with a warning.

## Next step

T-006 (data-scientist): cleaning, unit standardisation, monthly/seasonal statistics, three analytical datasets, methodology notebook — from `data/raw/t005/` + manifests.