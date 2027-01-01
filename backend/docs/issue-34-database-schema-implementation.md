# Issue #34 — Database Schema Implementation

| Field | Value |
|---|---|
| Issue | GitHub Issue #34 — Design and implement the database schema |
| Branch | `feature/issue-34-database-schema` |
| Implementation date | 1 January 2027 |
| Framework | Laravel 13 (PHP 8.4.29) |
| Target database | MySQL 8.4 LTS, InnoDB, utf8mb4 |
| Scope | Database migrations, Eloquent models, relationships and automated tests |
| Implementation status | All five stages complete and verified on SQLite and MySQL |
| Commit status | Changes are local and uncommitted, as required |

This document is standalone Issue #34 implementation documentation. It does not amend or replace any existing project documentation.

---

## 1. Summary

All 11 application tables defined in the database schema specification are now represented by migrations and Eloquent models.

- **Existing tables left unchanged:** `users`, `user_preferences`, `alert_rules`.
- **Existing table extended additively:** `alert_states` (three missing specification columns added via a new migration).
- **New tables:** `user_locations`, `weather_snapshots`, `air_quality_snapshots`, `daily_briefings`, `notifications`, `push_registrations`, `notification_deliveries`.
- **New migrations:** 8 (7 table creations + 1 additive alteration).
- **New models:** 7; **updated models:** `User`, `AlertRule`, `AlertState`.
- **Existing authentication migrations and behaviour:** untouched.
- **Existing documentation:** untouched.
- **Verification:** All five implementation stages are complete. The full test suite passed on SQLite (94 tests, 620 assertions) and on MySQL `climora_test` (94 tests, 620 assertions, 0 failures). See section 7 for details.

---

## 2. Approved design decisions applied

1. The `air_quality_snapshots` unique key includes `model`: (`cell_lat`, `cell_lon`, `provider`, `model`, `observed_at`).
2. The application notification model is `App\Models\Notification`, and the user relationship is `User::inboxNotifications()`. Laravel's `notifications:table` command was not run and the database notification channel is not used.
3. Sanctum's existing polymorphic `personal_access_tokens` migration is unchanged. Account-deletion token revocation remains an application-level concern.
4. `alert_states.forecast_start_at`, `alert_states.forecast_end_at` and `alert_states.advice_signature` were added through a new additive migration.
5. MySQL verification is intended for a separate `climora_test` database only. No destructive tests or migrations were run against `climora`.
6. `user_locations.latitude` and `user_locations.longitude` use `decimal(6,3)`; coordinate rounding remains application logic.
7. `condition_type` remains `varchar`; unrelated existing tests were not changed.
8. Existing `sessions` and `job_batches` tables were left untouched.
9. The cascade from `personal_access_tokens` to `push_registrations` and `notification_deliveries` is preserved and covered by tests.
10. No existing documentation was modified. This file is the only Issue #34 implementation documentation.

---

## 3. Migrations implemented

All new migrations are in `backend/database/migrations/` and sort after the pre-existing migrations.

| Migration | Purpose |
|---|---|
| `2027_01_02_000001_add_spec_columns_to_alert_states_table.php` | Adds nullable `forecast_start_at`, `forecast_end_at` (datetime) and `advice_signature` varchar(120) to `alert_states`; `down()` drops them. |
| `2027_01_02_000002_create_user_locations_table.php` | Creates `user_locations`. |
| `2027_01_02_000003_create_weather_snapshots_table.php` | Creates `weather_snapshots`. |
| `2027_01_02_000004_create_air_quality_snapshots_table.php` | Creates `air_quality_snapshots`. |
| `2027_01_02_000005_create_daily_briefings_table.php` | Creates `daily_briefings`. |
| `2027_01_02_000006_create_notifications_table.php` | Creates the application `notifications` table. |
| `2027_01_02_000007_create_push_registrations_table.php` | Creates `push_registrations`. |
| `2027_01_02_000008_create_notification_deliveries_table.php` | Creates `notification_deliveries`. |

No existing migration was edited or deleted.

### SQLite migration verification

On a temporary SQLite database file outside the repository:

- `php artisan migrate:fresh --force` — all 20 migrations ran successfully.
- `php artisan migrate:rollback --step=8 --force` — all 8 new migrations rolled back successfully.
- `php artisan migrate --force` — all 8 new migrations re-ran successfully.

The local MySQL `climora` database still has only the original 12 ran migrations; the 8 new migrations are `Pending` there by design.

---

## 4. Database schema implemented

### 4.1 `user_locations`

Columns: `id`; `user_id`; `latitude` decimal(6,3); `longitude` decimal(6,3); `cell_lat` decimal(4,1); `cell_lon` decimal(4,1); `place_name` varchar(120) nullable; `timezone` varchar(64); `source` varchar(16); `consented_at` timestamp nullable; `created_at`, `updated_at`.

- Unique: `user_locations_user_id_unique` (`user_id`).
- Index: `user_locations_cell_index` (`cell_lat`, `cell_lon`).
- Foreign key: `user_id` → `users(id)` on delete cascade.

### 4.2 `weather_snapshots`

Columns: `id`; `cell_lat`, `cell_lon` decimal(4,1); `provider` varchar(32); `observed_at`, `fetched_at` datetime; `temperature_c` decimal(4,1); `apparent_temperature_c` decimal(4,1) nullable; `relative_humidity_pct` tinyint unsigned nullable; `precipitation_mm` decimal(5,1) nullable; `precipitation_probability_pct` tinyint unsigned nullable; `wind_speed_kmh`, `wind_gust_kmh` decimal(5,1) nullable; `uv_index` decimal(3,1) nullable; `weather_code` smallint unsigned nullable; `is_day` boolean nullable; `forecast` json nullable; `created_at`, `updated_at`.

- Unique: `weather_snapshots_cell_provider_observed_unique` (`cell_lat`, `cell_lon`, `provider`, `observed_at`).
- Index: `weather_snapshots_fetched_at_index` (`fetched_at`).
- No user foreign key; snapshots are shared and outlive users.

### 4.3 `air_quality_snapshots`

Columns: `id`; `cell_lat`, `cell_lon` decimal(4,1); `provider` varchar(32); `model` varchar(32); `grid_km` smallint unsigned nullable; `observed_at`, `fetched_at` datetime; `us_aqi`, `european_aqi` smallint unsigned nullable; `pm2_5`, `pm10`, `ozone` decimal(6,1) nullable; `created_at`, `updated_at`.

- Unique: `air_quality_snapshots_cell_provider_model_observed_unique` (`cell_lat`, `cell_lon`, `provider`, `model`, `observed_at`).
- Index: `air_quality_snapshots_fetched_at_index` (`fetched_at`).
- No user foreign key.

### 4.4 `daily_briefings`

Columns: `id`; `user_id`; `local_date` date; `weather_snapshot_id` nullable; `status` varchar(16); `content` json nullable; `model_scores` json nullable; `model_version` varchar(64) nullable; `generated_at` datetime; `created_at`, `updated_at`.

- Unique: `daily_briefings_user_local_date_unique` (`user_id`, `local_date`).
- Foreign keys: `user_id` → `users(id)` cascade; `weather_snapshot_id` → `weather_snapshots(id)` set null.

### 4.5 `notifications`

Columns: `id`; `user_id`; `type` varchar(24); `alert_rule_id` nullable; `severity` varchar(16); `title` varchar(120); `body` varchar(500); `data` json nullable; `dedupe_key` varchar(120); `phase` varchar(16) nullable; `replace_tag` varchar(80) nullable; `valid_from`, `valid_until`, `superseded_at` datetime nullable; `suppressed_reason` varchar(32) nullable; `read_at` datetime nullable; `created_at`, `updated_at`.

- Unique: `notifications_user_dedupe_key_unique` (`user_id`, `dedupe_key`).
- Indexes: `notifications_user_created_at_index` (`user_id`, `created_at`); `notifications_user_read_at_index` (`user_id`, `read_at`).
- Foreign keys: `user_id` → `users(id)` cascade; `alert_rule_id` → `alert_rules(id)` set null.

### 4.6 `push_registrations`

Columns: `id`; `user_id`; `personal_access_token_id`; `registration_id` varchar(512); `registration_hash` char(64); `platform` varchar(16); `app_version` varchar(32) nullable; `notifications_enabled` boolean default true; `is_active` boolean default true; `last_registered_at` datetime; `last_success_at`, `last_failure_at` datetime nullable; `failure_count` tinyint unsigned default 0; `created_at`, `updated_at`.

- Unique: `push_registrations_personal_access_token_id_unique`; `push_registrations_registration_hash_unique`.
- Index: `push_registrations_user_active_index` (`user_id`, `is_active`).
- Foreign keys: `user_id` → `users(id)` cascade; `personal_access_token_id` → `personal_access_tokens(id)` cascade.

### 4.7 `notification_deliveries`

Columns: `id`; `notification_id`; `push_registration_id`; `status` varchar(16); `attempts` tinyint unsigned default 0; `last_error_code` varchar(60) nullable; `accepted_at` datetime nullable; `created_at`, `updated_at`.

- Unique: `notification_deliveries_notification_registration_unique` (`notification_id`, `push_registration_id`) — explicitly shortened for MySQL's 64-character identifier limit.
- Index: `notification_deliveries_status_updated_index` (`status`, `updated_at`).
- Foreign keys: `notification_id` → `notifications(id)` cascade; `push_registration_id` → `push_registrations(id)` cascade.

### 4.8 `alert_states` additions

Added columns: `forecast_start_at` datetime nullable; `forecast_end_at` datetime nullable; `advice_signature` varchar(120) nullable. Existing ownership unique key and composite foreign key (`user_id`, `alert_rule_id`) → `alert_rules(user_id, id)` cascade remain unchanged.

### 4.9 Existing tables (unchanged)

`users`, `user_preferences` and `alert_rules` retain their existing columns, indexes and foreign keys. No table was recreated and no existing column was altered.

---

## 5. Models and relationships

### New models (`backend/app/Models/`)

| Model | Fillable attributes (excluding `user_id` where user-owned) | Casts | Relationships |
|---|---|---|---|
| `UserLocation` | `latitude`, `longitude`, `cell_lat`, `cell_lon`, `place_name`, `timezone`, `source`, `consented_at` | decimals 3/3/1/1; `consented_at` datetime | `user()` belongsTo `User` |
| `WeatherSnapshot` | `cell_lat`, `cell_lon`, `provider`, `observed_at`, `fetched_at`, `temperature_c`, `apparent_temperature_c`, `relative_humidity_pct`, `precipitation_mm`, `precipitation_probability_pct`, `wind_speed_kmh`, `wind_gust_kmh`, `uv_index`, `weather_code`, `is_day`, `forecast` | coordinate/measurement decimals; integers; `is_day` boolean; datetimes; `forecast` array | `dailyBriefings()` hasMany `DailyBriefing` |
| `AirQualitySnapshot` | `cell_lat`, `cell_lon`, `provider`, `model`, `grid_km`, `observed_at`, `fetched_at`, `us_aqi`, `european_aqi`, `pm2_5`, `pm10`, `ozone` | coordinate/pollutant decimals; integers; datetimes | None (shared snapshot keyed by cell) |
| `DailyBriefing` | `local_date`, `weather_snapshot_id`, `status`, `content`, `model_scores`, `model_version`, `generated_at` | `local_date` date; `content`/`model_scores` array; `generated_at` datetime | `user()` belongsTo `User`; `weatherSnapshot()` belongsTo `WeatherSnapshot` |
| `Notification` | `type`, `alert_rule_id`, `severity`, `title`, `body`, `data`, `dedupe_key`, `phase`, `replace_tag`, `valid_from`, `valid_until`, `superseded_at`, `suppressed_reason`, `read_at` | `data` array; datetimes | `user()` belongsTo `User`; `alertRule()` belongsTo `AlertRule`; `deliveries()` hasMany `NotificationDelivery` |
| `PushRegistration` | `personal_access_token_id`, `registration_id`, `registration_hash`, `platform`, `app_version`, `notifications_enabled`, `is_active`, `last_registered_at`, `last_success_at`, `last_failure_at`, `failure_count` | booleans; datetimes; `failure_count` integer | `user()` belongsTo `User`; `personalAccessToken()` belongsTo Sanctum `PersonalAccessToken`; `deliveries()` hasMany `NotificationDelivery` |
| `NotificationDelivery` | `notification_id`, `push_registration_id`, `status`, `attempts`, `last_error_code`, `accepted_at` | `attempts` integer; `accepted_at` datetime | `notification()` belongsTo `Notification`; `pushRegistration()` belongsTo `PushRegistration` |

### Updated models

| Model | Changes |
|---|---|
| `User` | Added `userLocation()` hasOne `UserLocation`, `dailyBriefings()` hasMany `DailyBriefing`, `inboxNotifications()` hasMany `Notification`, `pushRegistrations()` hasMany `PushRegistration`. Existing traits, fillable/hidden attributes and relationships were not changed. Laravel's `Notifiable::notifications()` method was intentionally not overridden. |
| `AlertRule` | Added `notifications()` hasMany `Notification`. |
| `AlertState` | Added `forecast_start_at`, `forecast_end_at`, `advice_signature` to `$fillable`; added datetime casts for `forecast_start_at` and `forecast_end_at`. |

---

## 6. Tests added

New test files in `backend/tests/Feature/`:

| File | Coverage |
|---|---|
| `DatabaseSchemaTest.php` | All 11 application tables exist; `alert_states` added columns; all specified columns on the 7 new tables; explicit index names, columns, uniqueness and MySQL 64-character name check; foreign keys with expected `cascade` / `set null` delete rules. |
| `DatabaseRelationshipsTest.php` | All new model relationships from both sides; `AlertState` new columns fillable and cast; casts for all new models; `user_id` mass-assignment protection for new user-owned models; database defaults for `push_registrations` and `notification_deliveries`. |
| `DatabaseConstraintsTest.php` | Unique constraints (one location per user; weather snapshot key; air-quality key including `model`; one briefing per user/local date; notification dedupe per user; registration hash and token uniqueness; delivery pair uniqueness); cascade and set-null deletion rules including token → registration → deliveries, notification → deliveries, registration → deliveries, weather snapshot → briefing set-null, alert rule → notification set-null + state cascade, and full user deletion preserving shared snapshots. |

No existing test file was modified. Existing authentication and model tests continue to run unchanged.

---

## 7. Verification results

### SQLite and implementation verification (completed)

| Check | Command | Result |
|---|---|---|
| PHP syntax | `php -l` on all new migrations and models | PASS |
| Targeted SQLite tests | `php artisan test tests/Feature/DatabaseSchemaTest.php tests/Feature/DatabaseRelationshipsTest.php tests/Feature/DatabaseConstraintsTest.php` | PASS — 26 tests, 196 assertions |
| Full SQLite test suite | `php artisan test` | PASS — 94 tests, 620 assertions |
| SQLite fresh/rollback/re-migrate | `php artisan migrate:fresh --force`; `php artisan migrate:rollback --step=8 --force`; `php artisan migrate --force` against a temporary SQLite file | PASS — all migrations up, all 8 new migrations down, then up again |
| Code formatting | `vendor\bin\pint --test` | PASS |
| Whitespace check | `git diff --check` | PASS |
| Local MySQL state check | `php artisan migrate:status`, `php artisan db:show` | Confirmed `climora` unchanged: original 12 migrations ran, 13 tables; new migrations remain pending |

### MySQL verification (completed and verified)

MySQL verification of the new migrations and tests has completed successfully against the separate `climora_test` database. The `climora` database was not used for destructive testing.

| Field | Result |
|---|---|
| Command | `composer test:mysql` |
| Database | `climora_test` |
| PHP | 8.4.29 |
| PHPUnit | 12.5.50 |
| Tests | 94 passed |
| Assertions | 620 |
| Duration | 40.959 seconds |
| Failures | 0 |

The MySQL run verifies migrations, schema definitions, relationships, ownership constraints, uniqueness constraints, mass-assignment protections, cascade and set-null deletion rules, casts and authentication behaviour against MySQL 8.4. This includes MySQL-specific identifier lengths and cascade ordering. The MySQL run and the SQLite run both passed with 94 tests and 620 assertions.

---

## 8. Files created or modified

### Created

- `backend/database/migrations/2027_01_02_000001_add_spec_columns_to_alert_states_table.php`
- `backend/database/migrations/2027_01_02_000002_create_user_locations_table.php`
- `backend/database/migrations/2027_01_02_000003_create_weather_snapshots_table.php`
- `backend/database/migrations/2027_01_02_000004_create_air_quality_snapshots_table.php`
- `backend/database/migrations/2027_01_02_000005_create_daily_briefings_table.php`
- `backend/database/migrations/2027_01_02_000006_create_notifications_table.php`
- `backend/database/migrations/2027_01_02_000007_create_push_registrations_table.php`
- `backend/database/migrations/2027_01_02_000008_create_notification_deliveries_table.php`
- `backend/app/Models/UserLocation.php`
- `backend/app/Models/WeatherSnapshot.php`
- `backend/app/Models/AirQualitySnapshot.php`
- `backend/app/Models/DailyBriefing.php`
- `backend/app/Models/Notification.php`
- `backend/app/Models/PushRegistration.php`
- `backend/app/Models/NotificationDelivery.php`
- `backend/tests/Feature/DatabaseSchemaTest.php`
- `backend/tests/Feature/DatabaseRelationshipsTest.php`
- `backend/tests/Feature/DatabaseConstraintsTest.php`
- `backend/docs/issue-34-database-schema-implementation.md` (this file)

### Modified

- `backend/app/Models/User.php`
- `backend/app/Models/AlertRule.php`
- `backend/app/Models/AlertState.php`

No existing migrations, authentication code, documentation files or unrelated files were modified.

---

## 9. Conclusion

All five Issue #34 implementation stages are complete:

1. Migrations implemented and inspected.
2. Models and relationships implemented.
3. Comprehensive tests implemented and passing on SQLite.
4. MySQL verification completed successfully against `climora_test`.
5. Standalone Issue #34 implementation documentation completed.

The implemented schema matches the approved design decisions, preserves existing authentication behaviour and existing migrations, and has been verified on both SQLite and MySQL. All changes remain local and uncommitted for manual review.
