# Climora dataset v0.3.0

**Not training-ready. `dataset.csv` has a header and no rows, because no human annotation exists yet.**

The 5,808 weather-complete examples awaiting labels are in `../interim/weather_examples.csv`. The former 100-row pilot is kept at `../interim/pilot_v0.2.0_dataset.csv`.

Reports: `dataset_quality_report.md`, `label_distribution_report.md`, `coverage_report.md`. Workflow: `../../annotation_instructions.md`.

Rebuild from `ml/`:

```bash
pip install kgcpy
python -m climora_data.classify     # climate zones and candidate locations
python -m climora_data.full         # examples from saved responses, offline
python -m climora_data.report
python -m unittest discover -s tests
```

To add locations (needs network; the free Open-Meteo API is for non-commercial use):

```bash
python -m climora_data.collect_full --dry-run
python -m climora_data.collect_full
python -m climora_data.full
```

Then rebuild batches **only if no labels have been imported**: `python -m climora_data.annotation batches`. Adding locations after labelling starts needs a new batch-append step, which does not exist yet.
