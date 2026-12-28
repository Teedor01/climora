# Climora ML data pipeline

Weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0), used under the **non-commercial** free tier. Modelled data, not station observations. No training happens here.

**Status:** collection is off until `data/external/locations.csv` is filled. No live request has been tested from this code. The source (`historical_forecast`) is provisional until Treasure approves it and the probe shows what exists for Nigeria.

Run from `ml/`, **one step at a time, in this order**: each needs the output of earlier ones. `a.csv` and `b.csv` stand for the two annotators' filled sheets. No packages to install (Python 3.9+).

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
