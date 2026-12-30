# Data architecture

This document covers how data moves and is kept. Column-level detail is in [Database schema](../03-technical-specs/database-schema.md). Diagrams: [data model](../diagrams/05-data-model.md), [weather data flow](../diagrams/06-weather-data-flow.md).

## 1. Principles

| Topic | Rule |
|---|---|
| Ownership | Every user-owned table has `user_id` (deliveries are reached through their notification). Weather and air-quality snapshots are shared and contain no user data |
| Time | All timestamps are stored in UTC. The effective timezone for display and quiet hours is the location timezone when a location exists, otherwise the user's own timezone |
| Units | Internal values are metric. Conversion to the user's units happens only when responses are built |
| Deletion | No soft deletes. Deleting an account deletes its rows |
| JSON columns | Only for payloads always read whole: the hourly forecast, briefing content and notification data |
| Coarse location | Stored at about 1 km precision. The provider receives only the cell centre |

## 2. Weather data pipeline

Weather reaches users through stored snapshots. A scheduled job fetches each active cell once per cycle, validates and normalises the result, and stores it. API responses, briefings and alerts read the stored snapshot and never call the provider.

| Item | Decision |
|---|---|
| Cell | A location rounded to 0.1 degree. Weather is fetched for the cell centre. The position error is at most about 0.05 degrees, roughly 5.5 km, accepted for forecast data of this resolution (ASSUMPTION) |
| Active cell | Any cell containing at least one verified user's location |
| Weather refresh | Hourly per active cell, spread across the hour (ASSUMPTION) |
| Air-quality refresh | Every 6 hours, only for cells with at least one user who enabled air quality. The source model updates about every 12 hours |
| Cache | The snapshot table is the cache. There is no second cache layer in the MVP |
| Weather freshness | Fresh up to 90 minutes, stale from 90 minutes to 6 hours, expired after 6 hours |
| Air-quality freshness | Fresh up to 9 hours, stale from 9 to 24 hours, expired after 24 hours |
| Expired data | The API reports the expired state, hides figures and recommendations, and the app shows the last update time |
| Effect on alerts | Alerts are evaluated only from a fresh snapshot. Stale data raises nothing new and the app says alerting is paused |

### Internal data format

| Field | Unit | Required |
|---|---|---|
| `observed_at` | UTC instant | Yes |
| `temperature_c` | Degrees Celsius | Yes |
| `apparent_temperature_c` | Degrees Celsius | No |
| `relative_humidity_pct` | Percent | No |
| `precipitation_mm` | Millimetres in the hour | No |
| `precipitation_probability_pct` | Percent | No |
| `wind_speed_kmh`, `wind_gust_kmh` | Kilometres per hour | No |
| `uv_index` | Index | No |
| `weather_code` | Provider code, mapped to a Climora condition class in one mapping table | No |
| `is_day` | Boolean | No |
| `hourly[]` | The same fields per hour, 48 entries | No |

### Validation

Bounds describe physical plausibility. They are ASSUMPTIONS and not provider limits.

| Check | Rule | On failure |
|---|---|---|
| Required fields | `observed_at` and `temperature_c` present | Reject the snapshot |
| Temperature | Between minus 60 and 60 degrees Celsius | Reject the snapshot |
| Humidity | 0 to 100 | Set to null, log a warning |
| Precipitation | 0 to 300 mm per hour | Set to null, log a warning |
| Wind speed and gusts | 0 to 300 km/h | Set to null, log a warning |
| UV index | 0 to 20 | Set to null, log a warning |
| Timestamp | Not more than 15 minutes in the future and not older than 3 hours | Reject the snapshot |
| Forecast | At least 24 hourly entries | Store with a null forecast, log a warning, mark the briefing partial |

### Transformation chain

| Stage | Example | Produced by |
|---|---|---|
| Raw measurement | Temperature 36.4 degrees Celsius | Provider, validated by the adapter |
| Derived condition | Heat band: high | `ConditionDeriver` (pure function) |
| Recommendation | Model scores for labels such as `hydrate` | Trained model |
| Alert decision | Heat expected this afternoon | Alert state machine |
| Alert guidance | Light clothing, carry water | `AlertComposer` templates |
| User-facing message | Text and icon in the user's units | Templates and the app |

Only weather data comes from outside. Validation, derived conditions and alert decisions are deterministic code. Recommendations are predictions of a versioned model ([Recommendation model](recommendation-model.md)).

Training data is not part of the application database. Its structure and provenance are in [Recommendation model](recommendation-model.md#6-dataset), and no user data is used to train the model.

## 3. Air quality

Air quality is a separate feature, not part of weather.

| Aspect | Decision |
|---|---|
| Source | Open-Meteo Air Quality API. For Nigeria this is CAMS global model output at about 0.4 degrees (roughly 45 km), 3-hourly. It is model output and not station measurement |
| Opt-in | Off by default. Enabled in Settings |
| Labelling | Always shown as a modelled estimate with its grid size |
| Use in decisions | Informational only. Shown on Home, My Environment and as a briefing notice without advice (OD-35). No alert rule uses it in the MVP |
| Scale | US AQI bands by default (ASSUMPTION, OD-09) |
| Failure | Hidden when unavailable. It never blocks weather |

## 4. Data retention

Periods are ASSUMPTIONS to be confirmed (OD-12).

| Data | Kept | Mechanism |
|---|---|---|
| Weather and air-quality snapshots | 7 days. The forecast column is cleared after 24 hours | Scheduled prune command |
| Daily briefings | 30 days | Scheduled prune command |
| Model scores (internal) | 30 days, with their briefing row. Not exported | Scheduled prune command |
| Notifications and deliveries | 90 days. Users can also delete their own history | Scheduled prune command |
| Inactive push registrations | 30 days after deactivation | Scheduled prune command |
| Expired and revoked access tokens | Removed on a schedule | Scheduled prune of expired tokens (UNVERIFIED command name, confirm in Sanctum documentation) |
| Failed jobs | 7 days | `queue:prune-failed` |
| Account data | Until the user deletes the account | Deletion job |
| Application logs | 14 days | Log rotation |
| Backups | 30 days | Backup rotation. Deleted accounts remain in backups until they expire, and the privacy notice says so |

## 5. Deletion and user data isolation

Deleting an account runs a queued job that removes the user row. Foreign key cascades remove every user-owned row, and the job revokes all access tokens. Snapshots are unaffected because they contain no user data.

Isolation rests on three required layers: `user_id` on every user-owned table, controllers loading records only through the signed-in user's relationships, and policies that check ownership again.

Automated endpoint-isolation tests must verify that a user cannot access another user's records and expect a not-found or forbidden response. These controller, policy and endpoint-test requirements remain outstanding until the relevant endpoints are implemented.

The current database foundation additionally enforces alert-state ownership: the combination of `user_id` and `alert_rule_id` must reference an alert rule belonging to the same user. Model relationship tests verify this database ownership constraint.

## 6. Backup and recovery

| Item | Decision |
|---|---|
| Method | Nightly logical dump of the database, or the hosting provider's snapshot if one is chosen |
| Storage | Off the application server, encrypted |
| Rotation | 7 daily and 4 weekly copies (ASSUMPTION) |
| Targets | Recovery point of 24 hours and recovery time of a few hours (ASSUMPTION, no SLA) |
| Verification | A restore test into staging at the end of Phase 2 and before release |
| Secrets | The environment file and the Firebase service account are backed up separately from the database |
