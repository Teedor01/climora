# Database schema

MySQL 8.4 LTS, InnoDB, utf8mb4. Relationships are shown in [Diagram 05](../diagrams/05-data-model.md). Retention and deletion rules are in [Data architecture](../02-architecture/data-architecture.md#4-data-retention).

## 1. Conventions

| Topic | Rule |
|---|---|
| Keys | Unsigned bigint auto-increment primary keys |
| Time | All timestamps in UTC. Application timezone is UTC. Users' timezones are IANA names such as `Africa/Lagos` |
| Status and type columns | `varchar` with PHP backed enums in the application. MySQL `ENUM` is avoided because changing values needs a table alteration |
| JSON columns | Only for payloads always read whole |
| Deletion | No soft deletes |

## 2. Table inventory

| Table | Purpose |
|---|---|
| `users` | Accounts |
| `user_locations` | The user's one saved location and its cell |
| `user_preferences` | Units, quiet hours, notification and air-quality switches |
| `weather_snapshots` | Normalised weather per cell |
| `air_quality_snapshots` | Modelled air quality per cell, separate from weather |
| `daily_briefings` | One generated briefing per user per local day |
| `alert_rules` | Each user's alert conditions and thresholds |
| `alert_states` | Current state of each rule for each user |
| `notifications` | The inbox and history |
| `push_registrations` | FCM registration per app installation |
| `notification_deliveries` | Delivery status per notification and registration |
| Framework tables | `personal_access_tokens`, `password_reset_tokens` (unused under OD-20), `cache`, `cache_locks`, `jobs`, `failed_jobs`. No `sessions` table is needed for account email |

Two tables go beyond a minimal list. `air_quality_snapshots` exists because air quality has its own source, refresh rate and labelling. `notification_deliveries` exists because one notification can go to several installations, so delivery status needs its own rows.

Not created: a cells table (a cell is two rounded numbers), an alert events table (alert history is `notifications`), a providers table (the provider is configuration).

## 3. Relationships

| Relationship | Type | On delete | Notes |
|---|---|---|---|
| users to user_locations | One to one | Cascade | `user_id` unique. Multiple locations later means dropping that unique index |
| users to user_preferences | One to one | Cascade | `user_id` unique |
| users to alert_rules | One to many | Cascade | One row per condition and severity |
| alert_rules to alert_states | One to one | Cascade | `alert_states` uses a composite foreign key (`user_id`, `alert_rule_id`) referencing (`user_id`, `id`) on `alert_rules`, preventing a state from referencing another user's rule |
| users to daily_briefings | One to many | Cascade | One per local date |
| daily_briefings to weather_snapshots | Many to one, optional | Set null | Records the snapshot used |
| users to notifications | One to many | Cascade | |
| notifications to alert_rules | Many to one, optional | Set null | History survives rule deletion |
| notifications to notification_deliveries | One to many | Cascade | |
| users to personal_access_tokens | One to many | Cascade | One token per installation |
| personal_access_tokens to push_registrations | One to one | Cascade | Revoking a token removes the installation's registration |
| users to push_registrations | One to many | Cascade | |
| push_registrations to notification_deliveries | One to many | Cascade | |
| user_locations to snapshots | Logical, by `cell_lat` and `cell_lon` | none | No foreign key. Snapshots are shared and outlive any single user |

## 4. Data dictionary

Types are MySQL types. Every table also has `created_at` and `updated_at` unless noted.

### users

| Column | Type | Null | Notes |
|---|---|---|---|
| id | bigint unsigned | no | Primary key |
| name | varchar(120) | no | |
| email | varchar(255) | no | Unique |
| email_verified_at | timestamp | yes | |
| password | varchar(255) | no | Hash only |
| timezone | varchar(64) | no | Default `Africa/Lagos`. Fallback when no location exists |
| consented_at | timestamp | yes | When the privacy notice was accepted |
| privacy_policy_version | varchar(20) | yes | Version accepted |

### user_locations

| Column | Type | Null | Notes |
|---|---|---|---|
| id | bigint unsigned | no | Primary key |
| user_id | bigint unsigned | no | Foreign key to users, unique, cascade |
| latitude, longitude | decimal(6,3) | no | The application rounds to 2 decimals before storing (ASSUMPTION, about 1 km) |
| cell_lat, cell_lon | decimal(4,1) | no | Rounded to 0.1 degree by the application |
| place_name | varchar(120) | yes | Label shown to the user |
| timezone | varchar(64) | no | IANA name of the location |
| source | varchar(16) | no | `phone` or `manual` |
| consented_at | timestamp | yes | Required when source is `phone` |

Index on (`cell_lat`, `cell_lon`).

### user_preferences

| Column | Type | Null | Notes |
|---|---|---|---|
| id | bigint unsigned | no | Primary key |
| user_id | bigint unsigned | no | Foreign key, unique, cascade |
| temperature_unit | varchar(8) | no | Default `c` |
| wind_unit | varchar(8) | no | Default `kmh` |
| time_format | varchar(8) | no | Default `24h` |
| push_enabled | boolean | no | Default false |
| quiet_hours_enabled | boolean | no | Default false |
| quiet_start, quiet_end | time | yes | Default 22:00 and 07:00 when enabled |
| min_notify_severity | varchar(16) | no | Default `info` |
| air_quality_enabled | boolean | no | Default false |

### weather_snapshots

| Column | Type | Null | Notes |
|---|---|---|---|
| id | bigint unsigned | no | Primary key |
| cell_lat, cell_lon | decimal(4,1) | no | |
| provider | varchar(32) | no | `open-meteo` |
| observed_at | datetime | no | Provider's current-conditions time |
| fetched_at | datetime | no | When Climora stored it |
| temperature_c | decimal(4,1) | no | Required |
| apparent_temperature_c | decimal(4,1) | yes | |
| relative_humidity_pct | tinyint unsigned | yes | |
| precipitation_mm | decimal(5,1) | yes | |
| precipitation_probability_pct | tinyint unsigned | yes | |
| wind_speed_kmh, wind_gust_kmh | decimal(5,1) | yes | |
| uv_index | decimal(3,1) | yes | |
| weather_code | smallint unsigned | yes | Provider code mapped to a condition class |
| is_day | boolean | yes | |
| forecast | json | yes | Hourly values for the next 48 hours. Deliberate denormalisation: always read whole. Cleared after 24 hours by the prune command |

Unique on (`cell_lat`, `cell_lon`, `provider`, `observed_at`). A retried job that stores the same observation is treated as success.

### air_quality_snapshots

| Column | Type | Null | Notes |
|---|---|---|---|
| id | bigint unsigned | no | Primary key |
| cell_lat, cell_lon | decimal(4,1) | no | |
| provider, model | varchar(32) | no | For example `open-meteo`, `cams_global` |
| grid_km | smallint unsigned | yes | Model resolution, shown to the user |
| observed_at, fetched_at | datetime | no | |
| us_aqi, european_aqi | smallint unsigned | yes | |
| pm2_5, pm10, ozone | decimal(6,1) | yes | |

Same unique key pattern as weather snapshots.

### daily_briefings

| Column | Type | Null | Notes |
|---|---|---|---|
| id | bigint unsigned | no | Primary key |
| user_id | bigint unsigned | no | Foreign key, cascade |
| local_date | date | no | The user's local day |
| weather_snapshot_id | bigint unsigned | yes | Foreign key, set null |
| status | varchar(16) | no | `complete`, `partial` or `failed` |
| content | json | yes | User-facing items only: type, label (null for system items), category, priority, parameters, rendered text. Null when `failed` |
| model_scores | json | yes | **Internal.** Per-label scores. Never serialised, never exported |
| model_version | varchar(64) | yes | **Internal.** Model that produced the recommendations |
| generated_at | datetime | no | |

Unique on (`user_id`, `local_date`).

### alert_rules

| Column | Type | Null | Notes |
|---|---|---|---|
| id | bigint unsigned | no | Primary key |
| user_id | bigint unsigned | no | Foreign key, cascade |
| condition_type | varchar(40) | no | `heat`, `uv`, `humidity`, `rain`, `strong_wind` |
| severity | varchar(16) | no | `info`, `warning` or `critical` |
| enabled | boolean | no | Default true |
| threshold_value | decimal(6,1) | no | Raise when reached. User-adjustable within configured bounds |
| clear_value | decimal(6,1) | no | Hysteresis: the condition clears only past this value |
| cooldown_minutes | smallint unsigned | no | Default 180 (ASSUMPTION) |

Unique on (`user_id`, `condition_type`, `severity`). Rows are created from configuration defaults when the account is created.

### alert_states

| Column | Type | Null | Notes |
|---|---|---|---|
| id | bigint unsigned | no | Primary key |
| user_id | bigint unsigned | no | Foreign key, cascade |
| alert_rule_id | bigint unsigned | no | Part of a composite foreign key with `user_id`, referencing `alert_rules` (`user_id`, `id`) |
| status | varchar(16) | no | `clear`, `upcoming` or `active` |
| forecast_start_at | datetime | yes | Expected start of the condition |
| forecast_end_at | datetime | yes | Expected end |
| advice_signature | varchar(120) | yes | Summary of what was last said, to detect material change |
| episode_started_at | datetime | yes | Start of the current episode |
| last_evaluated_at | datetime | no | |
| last_value | decimal(6,1) | yes | Value at the last evaluation |
| last_notified_at | datetime | yes | |
| cooldown_until | datetime | yes | |

Unique on (`user_id`, `alert_rule_id`). The composite foreign key
(`user_id`, `alert_rule_id`) references (`user_id`, `id`) on `alert_rules`.
The referenced pair on `alert_rules` has a unique index to support this
ownership constraint.

### notifications

| Column | Type | Null | Notes |
|---|---|---|---|
| id | bigint unsigned | no | Primary key |
| user_id | bigint unsigned | no | Foreign key, cascade |
| type | varchar(24) | no | `alert`, `briefing` or `system` |
| alert_rule_id | bigint unsigned | yes | Foreign key, set null |
| severity | varchar(16) | no | |
| title | varchar(120) | no | |
| body | varchar(500) | no | May include the place name. The push body never does |
| data | json | yes | Navigation target and values |
| dedupe_key | varchar(120) | no | Rule id, local date, phase and revision, or episode start. Prevents duplicates |
| phase | varchar(16) | yes | `prepare` or `act` for alerts |
| replace_tag | varchar(80) | yes | Same for messages that replace one another on the phone |
| valid_from | datetime | yes | |
| valid_until | datetime | yes | No push after this time |
| superseded_at | datetime | yes | Set when newer advice replaces it |
| suppressed_reason | varchar(32) | yes | For example `quiet_hours`, `push_disabled`, `no_registration` |
| read_at | datetime | yes | |

Unique on (`user_id`, `dedupe_key`).

### push_registrations

| Column | Type | Null | Notes |
|---|---|---|---|
| id | bigint unsigned | no | Primary key |
| user_id | bigint unsigned | no | Foreign key, cascade |
| personal_access_token_id | bigint unsigned | no | Foreign key to the installation's Sanctum token, unique, cascade |
| registration_id | varchar(512) | no | The FCM identifier for this installation |
| registration_hash | char(64) | no | SHA-256 of the identifier, unique, used for lookups |
| platform | varchar(16) | no | `android` |
| app_version | varchar(32) | yes | Reported by the app |
| notifications_enabled | boolean | no | Reported by the app, default true |
| is_active | boolean | no | Default true |
| last_registered_at | datetime | no | Last time the app confirmed the identifier. Used to find registrations nearing FCM's inactivity expiry |
| last_success_at, last_failure_at | datetime | yes | |
| failure_count | tinyint unsigned | no | Default 0 |

### notification_deliveries

| Column | Type | Null | Notes |
|---|---|---|---|
| id | bigint unsigned | no | Primary key |
| notification_id | bigint unsigned | no | Foreign key, cascade |
| push_registration_id | bigint unsigned | no | Foreign key, cascade |
| status | varchar(16) | no | `pending`, `accepted`, `failed`, `invalid_registration`, `skipped` |
| attempts | tinyint unsigned | no | Default 0 |
| last_error_code | varchar(60) | yes | |
| accepted_at | datetime | yes | |

`accepted` means FCM accepted the message. It does not prove the phone displayed it. Unique on (`notification_id`, `push_registration_id`).

### email_codes (OD-20, not yet migrated)

| Column | Type | Null | Notes |
|---|---|---|---|
| id | bigint unsigned | no | Primary key |
| request_id | char(36) | no | UUID v4, unique |
| user_id | bigint unsigned | no | Foreign key to users, cascade |
| purpose | varchar(20) | no | Verification or reset |
| code_hash | char(64) | no | HMAC-SHA-256, never the code |
| expires_at | timestamp | no | |
| attempts | tinyint unsigned | no | Default 0, maximum 5 |
| consumed_at | timestamp | yes | |
| created_at | timestamp | no | |

Expired and consumed codes are pruned on a schedule.

## 5. Indexing strategy

| Table | Index | Serves |
|---|---|---|
| users | Unique `email` | Sign-in |
| email_codes | Unique `request_id`. Index (`user_id`, `purpose`, `created_at`) | Code lookup, issue limits |
| user_locations | Unique `user_id`. Index (`cell_lat`, `cell_lon`) | Owner lookup. Listing active cells and users in a cell |
| user_preferences | Unique `user_id` | Owner lookup |
| weather_snapshots, air_quality_snapshots | The unique key above, plus index on `fetched_at` | Latest snapshot per cell (order by `observed_at` descending), idempotent inserts, pruning |
| daily_briefings | Unique (`user_id`, `local_date`) | Today's briefing |
| alert_rules | Unique (`user_id`, `condition_type`, `severity`) | Rule lookup |
| alert_states | Unique (`user_id`, `alert_rule_id`) | State lookup during evaluation |
| notifications | Unique (`user_id`, `dedupe_key`). Index (`user_id`, `created_at`). Index (`user_id`, `read_at`) | Duplicate prevention, inbox paging, unread count |
| push_registrations | Unique `registration_hash`. Unique `personal_access_token_id`. Index (`user_id`, `is_active`) | Registration, sending |
| notification_deliveries | Unique (`notification_id`, `push_registration_id`). Index (`status`, `updated_at`) | One row per pair, retry sweep |

Other indexes are added only for a named slow query, confirmed with `EXPLAIN`.

## 6. Notes on framework tables

| Table | Note |
|---|---|
| `personal_access_tokens` | Created by the Sanctum install. Token column holds a hash. The `name` column holds the device name given at sign-in. The `expires_at` column is set from the configured expiration |
| `password_reset_tokens` | Unused once OD-20 is implemented. Left in place |
| `notifications` name clash | Laravel's own database notification channel would create a table with the same name. That channel is not used and its migration is not run |
