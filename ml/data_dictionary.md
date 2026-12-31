# Data dictionary: `weather_daily.csv`

One row per location per day, Africa/Lagos. All values are **modelled** Open-Meteo data, not station observations. Credit: [Weather data by Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0). Daily values are aggregated by this pipeline from hourly data.

"Instant" uses the values stamped 00:00 to 23:00. "Preceding" uses the values stamped 01:00 to the next day's 00:00, because each covers the hour before its stamp. A value is blank if any hour it needs is missing or implausible.

| Column | Unit | Hourly variable | Daily rule | Valid range |
|---|---|---|---|---|
| row_id | | | `location_id` + `_` + `date` | unique |
| date | YYYY-MM-DD | | local day | |
| location_id | | | from `locations.csv` | |
| temp_min_c | °C | temperature_2m (instant) | minimum | -60 to 60 |
| temp_max_c | °C | temperature_2m (instant) | maximum | -60 to 60 |
| feels_like_max_c | °C | apparent_temperature (instant) | maximum | -60 to 80 |
| humidity_avg_pct | % | relative_humidity_2m (instant) | mean, 1 decimal. **Pending Treasure's confirmation** | 0 to 100 |
| humidity_max_pct | % | relative_humidity_2m (instant) | maximum. **Pending Treasure's confirmation** | 0 to 100 |
| uv_max | index | uv_index (preceding), is_day | maximum over hours with daylight at either end | 0 to 20 |
| rain_total_mm | mm | precipitation (preceding) | sum (includes showers) | 0 to 300 per hour |
| rain_max_hourly_mm | mm | precipitation (preceding) | maximum | 0 to 300 |
| rain_prob_max_pct | % | precipitation_probability (preceding) | maximum | 0 to 100 |
| wind_max_kmh | km/h | wind_speed_10m (instant) | maximum of hourly values | 0 to 300 |
| gust_max_kmh | km/h | wind_gusts_10m (preceding) | maximum | 0 to 300 |
| climate_zone | | | from `locations.csv` (source recorded there) | |
| month | 1 to 12 | | from `date` | |
| data_source | | | `open-meteo:<source>:<model>` | |
| data_kind | | | always `modelled` | |

## Label files

| Column | Meaning |
|---|---|
| hydrate, heat_precaution, seek_shade, sun_protection, suitable_clothing, limit_outdoor_activity, rain_wind_precaution | `0` or `1`, assigned by people only |
| labeller_id | In `labels_raw.csv`, the annotator. In `labels_final.csv`, whoever agreed or settled the row |
| guideline_version | Version of the labelling guideline used |
| comment | Free text |
| review_status | `reviewed` is the only value that gets merged |
| annotator_ids | In `dataset.csv`, the two independent annotators |

`model = best_match` lets Open-Meteo combine weather models, and the mix can change over time and differ by variable. Rain probability comes from coarser ensemble models.

## What each variable means

All come from Open-Meteo hourly data (kind: **modelled**). Accepted limits above are sanity bounds (project assumptions), not physical or health limits.

| Column | Definition | Observed in probe data* | Main limitation |
|---|---|---|---|
| temp_min_c / temp_max_c | Lowest / highest air temperature at 2 m in the local day | 17.8 to 28.7 / 22.8 to 39.2 | Grid estimate; misses street-level urban heat |
| feels_like_max_c | Highest apparent temperature (combines temperature, humidity, wind, radiation) | 25.9 to 42.7 | Derived from other inputs; not the same as NiMet heat stress categories |
| humidity_avg_pct / humidity_max_pct | Mean / highest relative humidity at 2 m | 11.2 to 100 / 15 to 100 | Maximum is near 100 on many southern days, so it may add little |
| uv_max | Highest daylight UV index | 0.35 to 9.4 | Not checked against ground measurements |
| rain_total_mm / rain_max_hourly_mm | Daily precipitation sum / wettest hour | 0 to 129.3 / 0 to 25.8 | Convective storms are very local and can be missed or smoothed |
| rain_prob_max_pct | Highest hourly chance of precipitation | 0 to 100 | From coarser ensemble models; medians of 76 to 96 at southern points; only from 26 April 2024 |
| wind_max_kmh / gust_max_kmh | Highest sustained wind (10 m) / gust | 5.2 to 28.4 / 14.0 to 55.4 | Squall gusts are likely under-represented |

\*Six locations, 26 April 2024 to 26 December 2026. These are **not** national ranges.

## Missing values

- A blank means missing. It is never zero, and nothing is filled or interpolated.
- A daily value is blank if any hour it needs is missing or outside the accepted limits.
- In the collection report for 26 April 2024 to 26 December 2026, 971 of 975 days per location had every feature. The other four (3 to 6 December 2024) lack `rain_prob_max_pct`.
- Rows with a blank feature are not eligible for the labelling pilot; inference rejects them.

## Candidate variables, not yet collected

From the Open-Meteo Air Quality API (CAMS global, about 45 km, 3-hourly source, from August 2022). Needed only if a dust label is adopted.

| Proposed column | Unit | Daily rule | Valid range |
|---|---|---|---|
| dust_max_ugm3 | µg/m³ | maximum | 0 or more; upper limit to be agreed |
| pm10_mean_ugm3 | µg/m³ | mean | 0 or more; upper limit to be agreed |
| pm2_5_mean_ugm3 | µg/m³ | mean | 0 or more; upper limit to be agreed |

Visibility (NiMet's usual dust measure) has not been verified as available historically.


## Pilot source classification

Open-Meteo is approved for the **pilot only**, described as modelled data and credited (pull request review). `labelling_sheet.csv` and `weather_daily.csv` use `data_source=open-meteo:historical_forecast:best_match_default` and `data_kind=modelled`. `best_match_default` means the requests did not send a `models` parameter, so Open-Meteo applied its default. The detailed provenance subtype is `modelled_historical_forecast_stitched_timeseries`. These are archived forecast-model outputs in a stitched series, not direct station observations and not an issue-time-preserving archive of a single forecast run. `forecast_issue_time` and `forecast_lead_time` are intentionally blank in `data/interim/row_provenance.csv` because the source response does not expose them.

The registry currently uses `climate_zone=unclassified` until a defensible, cited geographic classification is approved. Do not train on the `unclassified` category as if it were a verified climate zone.

## Full dataset files (v0.3.0)

| File | Contents |
|---|---|
| `data/interim/weather_examples.csv` | Every complete location-day, 29 columns, labels blank |
| `data/interim/weather_provenance.csv` | Per row: URL, coordinates, retrieval time, hash, response file, classification, units. Joined on `row_id` |
| `data/interim/split_metadata.csv` | `time_split` (train to 2025-12-31, validation 2026-01-08 to 06-30, test from 07-08, `gap` between), `location_cluster` (within 100 km), `iso_week_block`. Proposed, OD-28 open |
| `data/interim/exclusions.csv` | Location-days left out, with the reason |
| `data/processed/dataset.csv` | Only rows with two independent annotations, resolved disagreements and the approved guideline |
| `data/processed/label_audit.csv` | Annotator IDs, third reviewer, disputed labels and batch per final row |

`climate_zone` now holds a Köppen-Geiger code from the 1986-2010 map of Rubel et al. (2017), read with kgcpy. This representation is **proposed**, not approved.

`data_kind` is `modelled`. The series is Historical Forecast output, not observation or reanalysis.

The older `merge_labels` command writes a different column set to the same `dataset.csv` path. Do not use it for this dataset.
