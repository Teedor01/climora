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
