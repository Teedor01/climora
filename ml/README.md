# Climora ML data pipeline

> **Pilot status (2026-12-28):** `data/processed/dataset.csv` contains 100 complete, real modelled Historical Forecast API location-days. See `data/processed/dataset_quality_report.md`. The labels are intentionally blank; formal annotation remains gated on OD-27 approval. Six locations are included; Baizare remains excluded pending coordinate verification. The source remains provisional pending OD-26 approval.

Weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0), used under the **non-commercial** free tier. Modelled data, not station observations.

**Status:** the pilot dataset is populated from previously saved successful Historical Forecast API responses. The location registry now contains six source-coordinate records; climate zones remain unclassified. The source (`historical_forecast`) is provisional until Treasure approves it (OD-26).

Run from `ml/`, **one step at a time, in this order**: each needs the output of earlier ones. `a.csv` and `b.csv` stand for the two annotators' filled sheets. The data pipeline needs no packages (Python 3.9+). Modelling needs `pip install -r requirements-model.txt`.

```
python -m unittest                      # tests, no network
python -m climora_data.probe            # which variables have values, from when
python -m climora_data.collect          # raw responses + weather_daily.csv
python -m climora_data.pilot            # 100-row empty labelling sheet
python -m climora_data.combine_labels a.csv b.csv
python -m climora_data.merge_labels     # reviewed rows -> data/processed/dataset.csv
```

## Steps

1. **Probe.** `python -m climora_data.probe --saved` rebuilds the report from saved responses without new requests. Uses `locations.csv`, or, while it is empty, the grid coordinates in `docs/05-quality/evidence/open-meteo/` (testing only). Read `data/probe/report.md`. It also shows what Previous Runs returns at one day ahead; nothing fills its gaps.
2. **Locations.** The team fills every column of `locations.csv`.
3. **Config.** In `config.json`, set `start_date` and `end_date` (at least two days ago) from the probe report. Set `source_approved_by` once Treasure approves; until then `collect` warns. Modelled data also needs team approval.
4. **Collect**, then **pilot**. Rows with any blank feature are not eligible for the pilot, and the count is printed. Check `data/interim/collection_report.json` first: if a feature is often blank, this excludes many days.
5. **Label.** Give each of two annotators their own copy of `labelling_sheet.csv`. Each fills the seven labels, `labeller_id` and `guideline_version` without seeing the other's. Do not edit the original sheet.
6. **Combine.** Writes `labels_raw.csv` (both answers), `disagreements.csv` and `labels_final.csv`. Where both people gave the same answer it is copied across; disagreements are left blank. Agreement and Cohen's kappa are printed.
7. **Resolve and review** `labels_final.csv` by hand: fill the blanks, put your ID in `labeller_id`, and set `review_status` to `reviewed`.
8. **Merge.** Missing values, labels other than 0 or 1, duplicates, fewer than two annotators, or weather that changed since labelling reject the whole merge. Unreviewed rows are left out and counted.

## Notes

- Raw responses are saved unchanged under `data/raw/`, each with a `.meta.json` holding the URL and retrieval time. Reruns reuse them; `collect --refresh` fetches again.
- Calls are throttled to 90% of the free limits (600/minute, 5,000/hour, 10,000/day, 300,000/month). Call weighting is our estimate, and usage by other tools on the same IP is not counted.
- Not built: collection of matched past forecasts with lead time (design document). The probe only reports support.
- Test fixtures in `tests/fixtures/` are hand-written numbers, not weather data.

## Responsibilities

The model picks Daily Briefing labels from weather features. It does not forecast, write text or affect Smart Alerts. Scores, cut-offs and model versions stay in the backend. Nothing here provides a rule-based fallback.

## Layout

| Path | Contents |
|---|---|
| `climora_data/` | Data collection and labelling tools (stdlib only) |
| `src/` | Dataset checks, splits, training, evaluation, inference, forecasts, ONNX export |
| `data/external/` | `locations.csv` |
| `data/raw/`, `data/interim/`, `data/processed/` | Source responses; weather and labels; `dataset.csv` and `forecast_features.csv` |
| `models/<version>/` | `model.joblib`, `metadata.json`, validation and test reports, `onnx/`. Synthetic runs go to `models/_synthetic/` (ignored by git) |
| `notebooks/eda.ipynb` | Exploratory analysis |
| `annotation_guidelines.md`, `data_dictionary.md` | Draft labelling guide; feature definitions |

## Data sources and licence

| Source | Use | Notes |
|---|---|---|
| Open-Meteo Historical Forecast | Training features | Archive starts about 2021 or 2022, depending on model |
| Open-Meteo Forecast (saved daily) | Forecast evaluation, lead 0 to 7 days | `python -m climora_data.save_forecast`, once a day |
| Open-Meteo Previous Runs | Probe only | Probe on 2026-12-28 found no UV or rain probability |
| Open-Meteo Historical Weather (reanalysis) | Supported, not default | |

Free tier: non-commercial only, fewer than 600 calls a minute, 5,000 an hour, 10,000 a day; data is CC BY 4.0 with attribution. Terms: https://open-meteo.com/en/terms. A commercial Climora would need a paid plan.

## After the dataset is merged

```
python -m src.agreement
python -m src.forecasts      # needs saved forecasts covering dataset days
python -m src.train
python -m src.export_onnx models\<version>
python -m src.evaluate models\<version>
```

Before `train`: set `holdout_locations` in `model_config.json`, and preferably fixed `val_start` and `test_start`. With them null, the split is 60/20/20 by distinct date and no location is held out. Before `evaluate`: agree pass marks with QA and record where they are in `acceptance_criteria_ref`. `evaluate` writes the test report once per model. Do not retrain to chase test results.

## Training and evaluation rules

- Candidates: Logistic Regression, CatBoost, LightGBM, one classifier per label. Highest validation macro F1 wins; ties go to the simpler one. Hyperparameters are fixed, not searched.
- Splits are date blocks with a 3-day gap. Held-out places appear only in test. A nearby training place can make a held-out place look easier than it is.
- Scaling is fitted on training rows only. Cut-offs are tuned on validation.
- The report has per-label precision, recall, F1 and positives; macro and micro; zone, season and held-out results; calibration (Brier and bins); missed safety rows; alert comparison (heat, UV, gust only); and results by forecast lead.

## Inference interface

Input: one JSON object with the 13 features in `data_dictionary.md`. Output: `{"labels": [...]}`.

```
python -m src.inference models\<version> < features.json
```

Missing, non-numeric, out-of-range or unknown-zone input, or a missing, altered or incomplete model, gives `{"error": "inference_failed"}` and exit code 1. The backend turns that into the `failed` record and `503 briefing_unavailable`; weather expiry (`503 weather_unavailable`) stays a backend check. `outside_training_range()` reports unusual inputs; what to do with them is open (OD-28). Load only model folders you trust.

## Serving status

ONNX export matches Python scores on synthetic models for all three algorithms (tolerance 0.0001). Loading in PHP or Laravel 13 is **not tested**, and PHP would have to reproduce `src/schema.py` encoding exactly. No backend code was changed.

## Unresolved decisions

| Item | Current provisional choice |
|---|---|
| Weather source and modelled data (OD-26) | Historical Forecast, not approved |
| Labels and guideline (OD-27) | Seven proposed labels, draft guideline |
| Humidity summary (OD-28) | Both average and maximum stored |
| Extra features beyond the design list | `temp_min_c`, `humidity_max_pct`, `rain_max_hourly_mm`, `wind_max_kmh` are included; confirm or drop |
| Cut-off objective | F1; a higher `threshold_beta` favours recall |
| Safety labels | All except `suitable_clothing` |
| Seasons | April to October treated as rainy everywhere, which is a simplification |
| Missing features (OD-30) | Rejected |
| Model file storage (OD-33) | Not decided; model files are not git-ignored |

## Known limitations

- No real dataset, labels, model or metrics exist.
- `save_forecast` has not been run against the live service.
- Training uses historical series while production will use live forecasts. Saved daily forecasts can measure that gap only for days collected from now on.
- A day missed by `save_forecast` cannot be recovered.
- `best_match` can mix different weather models across variables and dates.
- A 100-row pilot gives roughly 20 validation and 20 test rows before held-out rows are counted. That is enough to exercise the workflow, not to judge a model, and a rare label can stop training.


## Current reproducible pilot build

The saved probe responses were copied without modification into `data/raw/historical_forecast-evidence/`. The deterministic build reads those raw responses, aggregates the approved Africa/Lagos day windows and populates the existing `dataset.csv` schema.

Run from `ml/`:
```bash
python -m climora_data.build_from_probe
python -m climora_data.quality
python -m unittest discover -s tests
```

The live collection command remains available as described above. This execution environment could not resolve the external API host for a fresh request; no new response was fabricated. `row_provenance.csv` records the successful saved-response URLs, retrieval timestamps, HTTP status, response hashes, coordinates and explicit absence of issue-time/lead-time metadata.


## API plan and licence gate

The dataset itself is attributed under CC BY 4.0 (`Weather data by Open-Meteo.com`; indicate modifications). This does not mean every API endpoint is available on the free tier. Open-Meteo's current pricing page lists Historical Weather, Historical Forecast, Previous Runs and Single Runs among APIs requiring Professional or higher. The free API terms are non-commercial and specify request limits. Confirm the appropriate subscription and intended-use terms with Open-Meteo before further historical API collection or commercial use. See `data/interim/api_source_investigation.md`.
