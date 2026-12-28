# Dataset quality report — pilot v0.2.0

## Outcome

**100 real location-day weather examples** are populated in `dataset.csv` and are ready for annotation setup. No ground-truth labels were generated. No model was trained.

## Automated checks

- Exact existing dataset header/order: PASS (29 columns; no schema changes).
- Rows: 100.
- Unique location-days: 100.
- Duplicate location-days: 0.
- Date range: 2025-01-17 to 2026-12-20; all dates parse as ISO `YYYY-MM-DD`.
- Month coverage: all 12 calendar months represented.
- Locations: 6.
- Per-location counts: {'abuja': 17, 'akaka-remo-ogun': 17, 'awomukwu-abia': 17, 'lagos': 17, 'mkpanak-ibeno-akwa-ibom': 16, 'okopedi-okobo-akwa-ibom': 16}.
- Missing required weather feature values: 0 across 11 feature columns.
- Out-of-range values: 0 under the bounds in `ml/climora_data/features.py`.
- `temp_min_c > temp_max_c`: 0.
- `humidity_avg_pct > humidity_max_pct`: 0.
- `rain_max_hourly_mm > rain_total_mm`: 0.
- Data-kind consistency: 100 rows `modelled`; source provenance identifies them as Historical Forecast API stitched model output.
- Ground-truth labels populated: 0; label fields intentionally blank.
- Annotation identities: 0; no annotator identities were invented.
- Climate zone: all rows explicitly `unclassified`; geographic/climate classification remains a blocker for zone-level model features.
- Forecast issue time / lead time: blank on all 100 rows because the Historical Forecast API stitched series does not preserve run-level issue timestamps or lead times.

## Feature completeness and ranges

| Feature | Unit | Missing | Observed range |
|---|---:|---:|---:|
| `temp_min_c` | °C | 0 | 20.2 to 26.8 |
| `temp_max_c` | °C | 0 | 24.5 to 37.6 |
| `feels_like_max_c` | °C | 0 | 27.9 to 40.2 |
| `humidity_avg_pct` | % | 0 | 18.9 to 95.1 |
| `humidity_max_pct` | % | 0 | 26.0 to 100.0 |
| `uv_max` | index | 0 | 1.60 to 9.05 |
| `rain_total_mm` | mm/day | 0 | 0.0 to 28.7 |
| `rain_max_hourly_mm` | mm/hour | 0 | 0.0 to 8.4 |
| `rain_prob_max_pct` | % | 0 | 0 to 100 |
| `wind_max_kmh` | km/h | 0 | 5.6 to 21.8 |
| `gust_max_kmh` | km/h | 0 | 18.0 to 48.2 |

## Exclusions and unresolved quality matters

- Baizare, Kaduna was excluded. Evidence suggests the name may be `Maizare` in Dan Wata Ward, Soba LGA, but the old point (9.033392, 6.306228) is inconsistent with the Dan Wata/Soba area. Public records do not establish an exact Maizare point coordinate, so no replacement was guessed. See `../interim/baizare_coordinate_review.md`.
- Port Harcourt, Sokoto, Ugwuoba and Uyo have no complete historical-forecast response set in the saved probe archive used for this pilot; no new responses could be fetched in this execution environment.
- Coordinate checks: all six request coordinates fall within Nigeria's broad bounding box and are the exact coordinates recorded in the successful historical request URLs; this is not equivalent to independent settlement-centroid validation. Climate zones are not guessed. The registry marks all six included places `unclassified` pending sourced classification. The 100 rows are weather-feature complete but not yet suitable for training that uses a verified climate-zone feature.
- Historical Forecast values are model output, not direct station observations and not a contemporaneous forecast archive with preserved issue times.
- Unusual but physically plausible extremes are retained; they are not automatically discarded.

## Aggregation rules

Timezone is `Africa/Lagos` (UTC+01:00). The pipeline uses the approved local-day windows:
- Instantaneous variables: timestamps 00:00 through 23:00 local.
- Preceding-hour variables: timestamps 01:00 through the next day's 00:00 local.
- Temperature min/max: min/max of the 24 instantaneous hourly temperature values.
- Apparent temperature: maximum of the 24 instantaneous hourly apparent-temperature values.
- Humidity average/max: arithmetic mean (1 decimal) and maximum of the 24 instantaneous hourly values.
- Precipitation total/max: sum and maximum of the 24 preceding-hour amounts.
- Precipitation probability: maximum of the 24 preceding-hour values.
- Wind speed maximum: maximum of the 24 instantaneous hourly values.
- Gust maximum: maximum of the 24 preceding-hour values.
- Daylight UV maximum: maximum UV across hourly intervals where `is_day` is true at either endpoint; all required daylight UV values must be present.

## Annotation state

Two separate blank annotator sheets and an annotation tracking table have been created. `labels_raw.csv` is header-only until real independent submissions arrive. Agreement is not yet measurable. OD-27 remains open; do not begin formal annotation until the project approves the label definitions and guideline version. Unresolved rows must not enter training.

## Reproducibility

Run from `ml/`:
```bash
python -m climora_data.build_from_probe
python -m climora_data.quality
python -m unittest discover -s tests
```
Original response JSON and `.meta.json` files are preserved in `data/raw/historical_forecast-evidence/`.


## Template provenance caveat

The original template file was not present in the supplied ZIP. The 29-column schema was preserved from the existing header-only `dataset.csv`; a header-only file was reconstructed at `ml/data/templates/labelling_sheet_template.csv` and is checked by the build script. This is an exact schema/header preservation based on the prior scaffold, not proof of byte-identical original template provenance.
