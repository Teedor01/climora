# Proposed dataset structure and labelling approach

## Structure

One row per location per local day (Africa/Lagos). CSV, UTF-8. Key: `row_id` = `location_id` + `_` + `date`. Column definitions: [`../data_dictionary.md`](../data_dictionary.md). Empty sheet: [`../data/templates/labelling_sheet_template.csv`](../data/templates/labelling_sheet_template.csv).

| Group | Columns |
|---|---|
| Identity | row_id, date, location_id |
| Features | the 13 model features |
| Provenance | data_source, data_kind |
| Labels | seven 0/1 columns |
| Annotation | labeller_id, guideline_version, comment, review_status |

Files: raw responses (unchanged, with hash) -> `interim/weather_daily.csv` -> two independent label sheets -> `labels_final.csv` -> `processed/dataset.csv`.

## Labelling approach

1. Settle the label set (see [`labels.md`](labels.md)).
2. Pilot: 100 rows, two annotators working separately, following [`../annotation_guidelines.md`](../annotation_guidelines.md).
3. Measure Cohen's kappa per label. Proposed gate: 0.6 or higher; below that, rewrite the definition and repeat on new rows.
4. A third person settles disagreements. An expert reviews a sample, especially safety labels.
5. Main set (proposed): 1,000 to 1,500 rows spread across location and month, with unusual days deliberately included. Record how rows were sampled.

Labels are assigned by people only, never generated from thresholds.

## Splits

Split by date blocks with a 3-day gap and hold out whole locations. With 26 April 2024 to 26 December 2026, a plain 60/20/20 split puts the test set roughly in mid-June to December 2026, with little harmattan. Set `val_start` and `test_start` in `model_config.json` so that each held-back period contains both dry and rainy months.
