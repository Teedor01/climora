# Climora dataset-development execution summary — 2026-12-28

## Outcome

- Populated `ml/data/processed/dataset.csv` with **100** real location-day examples.
- Six locations, 2025-01-17 through 2026-12-20, all 12 calendar months.
- All 11 numeric weather feature columns are complete for all 100 rows.
- Seven label columns and annotator/review fields remain blank.
- No model training performed.
- Data is modelled Historical Forecast API output, not station observations.

## Successful saved API evidence

| Source | Preserved successful response sidecars | HTTP status | Use |
|---|---:|---:|---|
| Open-Meteo Historical Forecast | 42 | Counter({'200': 42}) | 100-row pilot source; complete 2025/2026 feature windows |
| Open-Meteo Previous Runs | 298 | Counter({'200': 298}) | Fixed-lead evidence; no UV or precipitation probability in the tested probe |
| Open-Meteo Historical Weather | 0 | No successful response in archive | Documentation investigated; live request blocked by DNS in this execution environment |

All original historical-forecast and previous-runs body/metadata files are retained under `ml/data/raw/`. Per-row references, URLs, request/returned coordinates, retrieval times, HTTP statuses and SHA-256 hashes are in `ml/data/interim/row_provenance.csv`.

## Locations and dates

| Location | Rows |
|---|---:|
| Abuja | 17 |
| Akaka-Remo, Ogun | 17 |
| Awomukwu, Abia | 17 |
| Lagos | 17 |
| Mkpanak, Ibeno, Akwa Ibom | 16 |
| Okopedi, Okobo, Akwa Ibom | 16 |
| **Total** | **100** |

Dates were sampled deterministically across the full 2025 calendar year and selected months in 2026. All 12 calendar months occur in the sample. The four locations without complete saved historical-forecast windows (Port Harcourt, Sokoto, Ugwuoba and Uyo) were not assigned fabricated values. Baizare was excluded pending place-name and coordinate resolution; see `ml/data/interim/baizare_coordinate_review.md`.

## Data classification and matching

- 100/100: modelled historical forecast stitched timeseries.
- 0: direct station observations.
- 0: ERA5/ERA5-Land reanalysis.
- 0: individual archived forecast runs with preserved issue timestamps.
- Historical Forecast stitched series does not preserve issue time/lead. Previous Runs provides fixed offsets, but the saved probe lacks UV and precipitation probability. Single Runs is the documented route for issue-time-preserving run retrieval; no live request was completed here.

## Annotation

Two independent blank annotation sheets, tracking, and header-only `labels_raw.csv` are prepared. No annotators are assigned, no labels are fabricated, and agreement is not calculated. Formal annotation remains gated by OD-27 approval. The `sun_protection` proposal is in `ml/data/interim/od27_sun_protection_proposal.md`; it is not approved.

## Quality and tests

- Quality checker: 100 rows, 100 unique location-days, zero errors, zero missing weather features.
- No duplicate location-days, invalid dates, missing numeric features, out-of-range values, inverted temperature bounds, humidity mean above maximum, or hourly rainfall maximum above daily total.
- Climate zones are `unclassified` pending sourced validation.
- Test suite: 28 tests; 18 passed, 10 skipped because optional modelling packages from `requirements-model.txt` are not installed.
- No model training or production code modification.

## Important limitations

1. The original `ml/data/templates/labelling_sheet_template.csv` was absent from the uploaded repository snapshot. A header-only copy was reconstructed from the existing `dataset.csv` header, preserving its 29 columns exactly. This is not proof of byte-identical original-template provenance.
2. The new live API attempt failed before reaching Open-Meteo because DNS resolution was unavailable. The 42 Historical Forecast and 298 Previous Runs successful responses are previously saved source evidence, not newly retrieved in this execution.
3. The Open-Meteo pricing page currently lists Historical Forecast, Historical Weather, Previous Runs and Single Runs APIs as requiring the Professional plan or higher. The data's CC BY 4.0 licence and the API service entitlement are separate. Confirm the required plan before additional collection or commercial deployment.
4. OD-26 source/model approval, OD-27 label/annotation approval, OD-28 humidity-summary confirmation, climate-zone validation, and run-level forecast matching remain open.
