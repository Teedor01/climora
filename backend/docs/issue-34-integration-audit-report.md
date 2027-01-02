# Issue #34 Integration Audit Report

**Branch:** `feature/issue-34-database-schema`  
**HEAD:** `9f18fa0e6ed7a3f9599331c3f82c0cc392bc0ba5`  
**Audit date:** 2 January 2027  
**Target merge branch:** `backend` (`b3bdae1223ff80ae6341f041733598694dafd905`)

## 1. Executive summary

The combined branch cleanly integrates Issue #34 with `backend` and `main`. `main`, `backend`, `origin/main` and `origin/backend` are all ancestors of HEAD. The merge commit is a clean two-parent merge with no conflict-resolution modifications. Comparing `backend..HEAD` shows only the 22 expected Issue #34 files (all additions or modifications, no deletions or unrelated changes).

Issue #34 implements the eight migrations, seven new models, updates to `User`, `AlertRule` and `AlertState`, and three database test files. Schema definitions broadly match `docs/03-technical-specs/database-schema.md`: column types, indexes, unique constraints, role of nullable fields, and cascade/set-null rules all align. Authentication code from `backend` is untouched and all authentication tests pass.

Independent test execution on SQLite in-memory passed **97 tests / 659 assertions**. No critical blocker was found. However, the merged branch has warnings that must be tracked before future feature endpoints use these tables: cross-tenant foreign-key ownership is not enforced by the schema on several links, the final integrated HEAD has not been MySQL-tested, rollback is not covered by an automated test, and the Issue #34 implementation document contains stale test/commit status.

**Final verdict: APPROVED WITH WARNINGS.**

## 2. Git integration verification

- Current branch: `feature/issue-34-database-schema`.
- Merge commit: `9f18fa0 merge: sync issue-34 with latest backend`.
- Merge parents: `d752bf3` (`feat(database): implement Climora database schema (#34)`) and `b3bdae1` (`merge: update backend with latest main`).
- Ancestry checks all passed (`git merge-base --is-ancestor` exit code 0): local `main`, local `backend`, `origin/main`, `origin/backend`.
- Merge base of `d752bf3` and `b3bdae1`: `574b201`.
- The issue branch and backend branch modified no common files after the merge base; `git diff-tree --cc HEAD` is empty, indicating no conflict-resolution delta was introduced by the merge.
- `git diff --stat b3bdae1 HEAD` reports exactly 22 files changed, 1,994 insertions, 0 deletions, all under `backend/`:
  - 8 new migrations
  - 7 new models
  - modifications to `User.php`, `AlertRule.php`, `AlertState.php`
  - 3 new test files
  - `backend/docs/issue-34-database-schema-implementation.md`
- No Android files, routes, controllers, authentication files, existing migrations, or unrelated files were changed relative to `backend`.
- `git diff --check backend...HEAD` was clean.
- Remote divergence:
  - `origin/feature/issue-34-database-schema` is at `d752bf3`; local branch is 16 commits ahead because it contains the backend/main history plus the merge commit `9f18fa0`. The local merge commit is unpushed.
  - `backend` equals `origin/backend` at `b3bdae1`.
  - Local `main` at `0a7aedb` is behind `origin/main` at `409d8e8` by two documentation commits, but `origin/main` is included in HEAD through `b3bdae1`.
- No unexpected deletions or overwritten files were detected.

## 3. Database migration review

Reviewed migrations `2027_01_02_000001` through `2027_01_02_000008`:

- Ordering is valid: new tables only reference tables already created earlier, and `alert_states` is altered after its prerequisite ownership migration. `weather_snapshots` precedes `daily_briefings`; `notifications` and `push_registrations` precede `notification_deliveries`.
- Foreign keys, delete rules, unique keys, and indexes match the schema specification:
  - `user_locations`: unique `user_id`, cascade on user; cell index.
  - `weather_snapshots`: unique cell/provider/observed key; `fetched_at` index.
  - `air_quality_snapshots`: unique key includes `model`; `fetched_at` index.
  - `daily_briefings`: unique user/local date; user cascade; weather snapshot set-null.
  - `notifications`: unique user/dedupe key; user cascade; alert rule set-null; inbox/unread indexes.
  - `push_registrations`: unique token and registration hash; user cascade; token cascade; user/active index.
  - `notification_deliveries`: unique notification/registration pair; both FKs cascade; status/updated index.
  - `alert_states`: additive nullable `forecast_start_at`, `forecast_end_at`, `advice_signature`.
- All explicit index names are within MySQL's 64-character limit.
- Column types and defaults match the documented MySQL schema, except that domain bounds are application-level rather than database-enforced (see W6).
- Existing tables are not destructively altered. The only alteration to an existing table is additive nullable columns on `alert_states`.
- `down()` methods are present and reverse order appears safe, but rollback is not covered by automated tests and is destructive to new data (see W3).
- Target MySQL was not re-tested on final integrated HEAD during this audit due read-only restrictions (see W2).

## 4. Model and relationship review

Verified new models:

- `AirQualitySnapshot`: fillable snapshot fields, decimal/integer/datetime/array casts; no user relation by design.
- `WeatherSnapshot`: fillable fields, coordinate/measurement/integer/boolean/datetime/array casts; `dailyBriefings()` relation.
- `UserLocation`: coordinate casts and datetime cast; `user()` relation; `user_id` excluded from fillable.
- `DailyBriefing`: date/array/datetime casts; `user()` and `weatherSnapshot()` relations; `user_id` excluded from fillable.
- `Notification`: array/datetime casts; `user()`, `alertRule()`, `deliveries()` relations; `user_id` excluded from fillable.
- `PushRegistration`: boolean/datetime/integer casts; `user()`, `personalAccessToken()`, `deliveries()` relations; `user_id` excluded from fillable.
- `NotificationDelivery`: integer/datetime casts; `notification()` and `pushRegistration()` relations.

Existing model changes:

- `User` retains its existing traits, fillable/hidden attributes, and auth behavior; it adds `userLocation()`, `dailyBriefings()`, `inboxNotifications()`, and `pushRegistrations()`, and does not override `Notifiable::notifications()`.
- `AlertRule` adds `notifications()`.
- `AlertState` adds the three new specification columns to `$fillable` and datetime casts for `forecast_start_at`/`forecast_end_at`.

Relationship names and foreign keys are consistent; no duplicate or conflicting inverse relationships were found. New user-owned models correctly block mass assignment of `user_id`. However, other ownership-bearing foreign keys remain mass-assignable and are not constrained for same-user ownership (see W1). Database defaults on `PushRegistration` and `NotificationDelivery` are not reflected on newly created model instances until refreshed (see W5).

## 5. Authentication regression review

No authentication regression from Issue #34 was found:

- `git diff b3bdae1 HEAD` contains no changes to `backend/app/Http/Controllers/Auth/`, `backend/app/Support/`, authentication routes, middleware, or auth tests.
- Login security remains intact: generic failure response, dummy password hash verification for unknown email, per-email/per-IP login throttling, and security-channel logging of success/failure.
- Password change validates current password, enforces password rules and 72-byte upper bound, preserves current token, and revokes other tokens. Token revocation now correctly cascades to push registrations and deliveries through the schema.
- Password reset changes the password and revokes all user tokens; database-level cascade tests verify token -> registration -> delivery deletion.
- Rate limiters for login, logout, password change, verification resend, and profile remain configured and tested.
- Password reset and email verification tests pass; verification remains signed-link flow as documented in current implementation notes.
- Existing user relationships (`userPreference`, `alertRules`, `alertStates`) remain and pass tests.
- Pre-existing authentication documentation/logging observations are listed as W8 and W9; they were not introduced by Issue #34.

## 6. Test results

Commands executed safely:

- `php -l` on all new migrations, models, and database tests: **no syntax errors**.
- `php vendor/bin/phpunit --do-not-cache-result --colors=never` from `backend/`: **PASS — 97 tests, 659 assertions**, SQLite in-memory (`DB_CONNECTION=sqlite`, `DB_DATABASE=:memory:` forced by `phpunit.xml`).
- `.phpunit.result.cache` was not modified by the test run.

Not executed due read-only/persistent-data restrictions:

- `composer test:mysql` / MySQL test suite: would use and wipe the persistent `climora_test` database and runs `config:clear`, which modifies project cache files.
- `php artisan migrate:fresh`, `migrate:rollback`, or any migration against a file/persistent database.
- Pint or any auto-formatter/fixer.
- Android Gradle tests/build: generate build outputs and cache files.

Test quality observations:

- New database tests genuinely cover table presence, columns, index names/uniqueness, foreign-key delete rules, relationships, casts, defaults, uniqueness constraints, mass-assignment protection for `user_id`, and cascade/set-null behavior.
- `DatabaseSchemaTest` does not assert column nullability/type details or MySQL behavior directly.
- `DatabaseConstraintsTest` catches generic `QueryException`, which can pass for a wrong database error rather than proving the intended unique constraint failed (W4).
- No automated rollback test exists.
- No tests verify cross-user ownership for notifications/deliveries/push registrations because those constraints do not exist (W1).
- No tests verify that auth flows (logout/password change/reset) remove associated push registrations, except indirect token-cascade tests.
- Test execution side effect: ignored daily log files under `backend/storage/logs/` were appended by PHPUnit logging. No tracked files changed.

The reported 97/659 result is sufficient as a SQLite functional baseline, but not sufficient alone to approve production deployment without MySQL verification and the missing coverage listed above.

## 7. Android/API compatibility review

- Issue #34 changes no routes, controllers, API resources, or response contracts. `backend/routes/api.php` still exposes only existing auth, app-config, and `/me` endpoints.
- Android's only implemented API call is `POST auth/register` in `AuthApi.kt`; request fields (`name`, `email`, `password`, `password_confirmation`, `accept_privacy`, `device_name`) match `RegistrationController`.
- Android parses both Laravel-style `{message, errors}` and the backend's `{error: {details}}` envelope; registration response fields (`token`, `expires_at`, `user.email_verified`) match the backend response.
- Android password minimum is 10 characters, matching current backend `Password::min(10)`. This differs from the approved OD-20 design documented as 8 characters, but the documentation explicitly notes the backend still uses 10 and this is pre-existing, not caused by Issue #34 (W9).
- No endpoints exist yet for locations, briefings, notifications, push registrations, or preferences updates. This is expected for a schema-only Issue #34 and is not a missing Issue #34 endpoint; it does mean the new schema is not yet usable from Android (W13).
- Android tests/build were not run due read-only restrictions; static inspection found no contract mismatch.

## 8. Security and data integrity findings

Primary risks are the cross-tenant foreign-key gaps (W1), model fillability of ownership foreign keys, pending domain validation (W6), coordinate precision reliance (W10), and latent notification-table name clash (W11). No directly exploitable new endpoint exists on this branch because Issue #34 adds no controllers/routes.

## 9. Critical issues

None identified.

## 10. Warnings and recommendations

### W1 — HIGH — Cross-user ownership is not enforced by the schema for several relationships
- **File paths:** `backend/database/migrations/2027_01_02_000006_create_notifications_table.php`, `...000007_create_push_registrations_table.php`, `...000008_create_notification_deliveries_table.php`, `backend/app/Models/Notification.php`, `PushRegistration.php`, `NotificationDelivery.php`.
- **Relevant class/migration:** `notifications.alert_rule_id` FK; `push_registrations.user_id`/`personal_access_token_id` FKs; `notification_deliveries.notification_id`/`push_registration_id` FKs; corresponding model `$fillable` arrays.
- **Explanation:** The database verifies referenced rows exist but does not verify they belong to the same user. A notification could reference another user's alert rule; a delivery could pair one user's notification with another user's registration; a push registration could pair a user with another user's token. `alert_rule_id`, `personal_access_token_id`, and `push_registration_id` are fillable, so a future endpoint that mass-assigns client input could persist a cross-tenant link.
- **Evidence:** Migrations use single-column `constrained()` calls, unlike the composite ownership FK on `alert_states`. Tests only verify cross-user rejection for `AlertState` (`ModelRelationshipsTest::test_alert_state_cannot_reference_another_users_alert_rule`), and mass-assignment tests only check `user_id`.
- **Recommended action:** Before implementing notification/push endpoints, derive ownership foreign keys server-side from the authenticated user/current token and enforce policies/service validation; add cross-user isolation tests for every endpoint. Consider composite constraints where compatible with nullable set-null behavior.

### W2 — MEDIUM — Final integrated HEAD has not had the MySQL suite re-run
- **File paths:** `backend/docs/issue-34-database-schema-implementation.md` §7; `backend/phpunit.mysql.xml`; `backend/tests/TestCase.php`.
- **Relevant class/migration:** All Issue #34 migrations; MySQL test configuration `climora_test`.
- **Explanation:** The documentation reports a MySQL pass at 94 tests/620 assertions on the pre-merge Issue #34 tree. The integrated HEAD adds backend auth review tests and now has 97 tests/659 assertions; SQLite passing does not independently validate MySQL index lengths, FK behavior or cascade ordering.
- **Evidence:** Independent run on final HEAD passed 97/659 on SQLite only. MySQL execution was not performed because it would modify persistent `climora_test` data and run `config:clear`.
- **Recommended action:** Run `composer test:mysql` on the final merge commit in CI or against a disposable MySQL database before merging/deploying; update the report with the final result.

### W3 — MEDIUM — Rollback paths are not covered by automated tests and are destructive
- **File paths:** `backend/database/migrations/2027_01_02_000001` through `...000008` (`down()` methods); `backend/docs/issue-34-database-schema-implementation.md` §7.
- **Relevant migration:** All eight Issue #34 migrations.
- **Explanation:** `down()` methods are present and statically appear to reverse safely, but no test executes rollback/re-migration. Rolling back after production use drops tables or columns and discards data.
- **Evidence:** No test references `migrate:rollback`; documentation claims only a manual temporary SQLite check.
- **Recommended action:** Add an automated migration up/rollback/up check in CI on disposable SQLite/MySQL databases and document backup requirements before production rollback.

### W4 — LOW — Generic `QueryException` assertions can pass for unintended reasons
- **File path:** `backend/tests/Feature/DatabaseConstraintsTest.php`.
- **Relevant methods:** `test_user_can_have_only_one_location`, `test_weather_snapshot_unique_key_prevents_duplicate_observations`, `test_air_quality_unique_key_includes_model`, `test_user_can_have_only_one_briefing_per_local_date`, `test_notification_dedupe_key_is_unique_per_user`, `test_push_registration_hash_and_token_are_unique`, `test_notification_delivery_pair_is_unique`.
- **Explanation:** Catching any `QueryException` or using `expectException(QueryException::class)` proves some database error occurred, not necessarily the intended unique constraint violation.
- **Evidence:** No assertion checks SQLSTATE/message/driver error code for duplicate key; a column/default regression could still satisfy the exception expectation.
- **Recommended action:** Assert the specific unique-constraint failure code/message where portable, or add dedicated assertion helpers; keep generic exceptions only where database-driver differences require it.

### W5 — LOW — Database defaults are not exposed immediately on newly created models
- **File paths:** `backend/app/Models/PushRegistration.php`, `backend/app/Models/NotificationDelivery.php`; migrations `...000007` and `...000008`.
- **Relevant methods/columns:** `notifications_enabled`, `is_active`, `failure_count`, `attempts`.
- **Explanation:** Defaults exist in the database, but models do not declare `$attributes` defaults. After `create()` without refreshing, boolean/counter attributes can be `null` in memory even though persisted values are database defaults.
- **Evidence:** `DatabaseRelationshipsTest::test_issue_34_models_apply_specified_defaults()` calls `->fresh()` before asserting the defaults, masking this behavior.
- **Recommended action:** Define model default attributes (or consistently refresh models) and add tests asserting defaults immediately after creation.

### W6 — LOW — Domain bounds and enumerated values rely entirely on future application validation
- **File paths:** `backend/database/migrations/2027_01_02_000002_create_user_locations_table.php`, `...000003_create_weather_snapshots_table.php`, `...000004_create_air_quality_snapshots_table.php`, `...000006_create_notifications_table.php`, `...000007_create_push_registrations_table.php`, `...000008_create_notification_deliveries_table.php`.
- **Relevant columns:** latitude/longitude, percentage fields, `source`, status/type/severity/platform/phase values, `failure_count`/`attempts`.
- **Explanation:** Database columns accept values outside documented domains (for example latitude outside -90..90, percentages above 100, arbitrary status strings, and counter values up to 255). The schema specification delegates enum/business validation to application code, and no write endpoints currently exist.
- **Evidence:** Columns are plain decimal/unsigned tinyint/varchar without CHECK constraints; no endpoint validation exists yet.
- **Recommended action:** Enforce ranges and enums in Form Requests/services with tests before endpoints ship; add CHECK constraints where practical; cap or reset failure/attempt counters.

### W7 — LOW — Issue #34 implementation documentation is stale and inaccurate
- **File path:** `backend/docs/issue-34-database-schema-implementation.md` (§1, §7, §8, §9).
- **Relevant sections:** Summary, verification results, file list, conclusion.
- **Explanation:** It states changes are “local and uncommitted” although committed as `d752bf3` and merged as `9f18fa0`; it reports 94 tests/620 assertions while integrated HEAD has 97/659; MySQL results describe the pre-integration tree.
- **Evidence:** `git log` shows the commits; independent PHPUnit run reports 97/659.
- **Recommended action:** Update test counts, commit/merge status and verification scope after integration, or mark the document as historical if retained.

### W8 — LOW — Password-change security event is not logged (pre-existing)
- **File paths:** `backend/app/Http/Controllers/Auth/ChangePasswordController.php`; `docs/05-quality/security-requirements.md` (§1 Logging and audit).
- **Relevant method:** `ChangePasswordController::__invoke`.
- **Explanation:** Security requirements list password changes among audited events, but this controller does not write a security-channel event. Existing tests also do not assert it. This predates Issue #34 and was not caused by the database merge.
- **Evidence:** No `Log::channel('security')` call in `ChangePasswordController`; other auth controllers log events.
- **Recommended action:** Add `auth.password_changed` security log with user ID and request ID, and a corresponding test; track separately if outside Issue #34 scope.

### W9 — LOW — Approved 8-character password rule differs from 10-character implementation
- **File paths:** `docs/03-technical-specs/authentication.md`, `docs/03-technical-specs/api-specification.md`, `backend/app/Http/Controllers/Auth/RegistrationController.php`, `ChangePasswordController.php`, `ResetPasswordController.php`, `android/app/src/main/java/com/climora/app/domain/RegistrationValidator.kt`, `android/app/src/main/res/values/strings.xml`.
- **Relevant rules:** `Password::min(10)` / Android `PASSWORD_MIN = 10` vs documented OD-20 minimum 8.
- **Explanation:** This is a documented pre-existing divergence, not an Issue #34 regression. Android and backend currently agree at 10, so registered clients are compatible; docs describe the approved future design.
- **Evidence:** Backend and Android both enforce 10; `authentication.md` explicitly notes current backend still uses 10.
- **Recommended action:** Implement the OD-20 change consistently in backend, Android and tests in a separate task; do not mix it into Issue #34.

### W10 — LOW — Location privacy precision depends on future application rounding
- **File paths:** `backend/database/migrations/2027_01_02_000002_create_user_locations_table.php`, `backend/app/Models/UserLocation.php`.
- **Relevant columns/casts:** `latitude`/`longitude` `decimal(6,3)` and `decimal:3` casts.
- **Explanation:** The privacy design says the application rounds coordinates to two decimals (~1 km) before storage, but the schema allows three decimals (~111 m) and the model performs no rounding. Future endpoints could accidentally store finer coordinates.
- **Evidence:** Schema comment/documentation delegates rounding to application logic; no current endpoint stores locations.
- **Recommended action:** Enforce rounding in the future location service/model mutator and test stored precision; keep schema decision documented.

### W11 — LOW — `notifications` table name conflicts with Laravel's database notification channel if used later
- **File paths:** `backend/database/migrations/2027_01_02_000006_create_notifications_table.php`, `backend/app/Models/User.php`.
- **Relevant classes/methods:** `App\Models\Notification`, `User` using `Notifiable`, `Notifiable::notifications()`.
- **Explanation:** The custom `notifications` table lacks Laravel `DatabaseNotification` morph columns. Mail notifications currently work because `VerifyEmailNotification`/`ResetPasswordNotification` use only the `mail` channel. Calling `$user->notifications()` or enabling the database channel would query incompatible columns.
- **Evidence:** Implementation documentation explicitly records this design decision; grep shows current notifications use `return ['mail']`.
- **Recommended action:** Keep the architecture guardrail documented and avoid the database notification channel, or add a test/static check preventing accidental use.

### W12 — INFORMATIONAL — `users -> personal_access_tokens` is app-level, not a DB cascade
- **File paths:** `backend/database/migrations/2026_12_24_222902_create_personal_access_tokens_table.php`, `docs/03-technical-specs/database-schema.md` (§3), `backend/docs/issue-34-database-schema-implementation.md` (§2 decision 3).
- **Relevant migration:** Sanctum polymorphic `tokenable` columns.
- **Explanation:** The schema relationship table describes cascade deletion, but the polymorphic Sanctum table has no foreign key to `users`. Deleting a user through SQL leaves orphaned token rows; packages/application must revoke tokens. The Issue #34 document explicitly states account-deletion revocation remains application-level.
- **Evidence:** `morphs('tokenable')` has no FK; `PushRegistration` cascades from both user and token, covering registrations.
- **Recommended action:** Implement account deletion service to revoke tokens and clean registrations explicitly; clarify the schema documentation if needed.

### W13 — INFORMATIONAL — New schema is not yet exposed through API endpoints
- **File paths:** `backend/routes/api.php`, `android/app/src/main/java/com/climora/app/data/api/AuthApi.kt`.
- **Relevant routes:** Existing auth/app-config/me routes only; Android only calls registration.
- **Explanation:** This is expected for Issue #34 scope (schema/models only), not a defect. It should not be reported as a completed Android feature.
- **Evidence:** Route list and Android API interface contain no endpoints for the seven new tables.
- **Recommended action:** Implement API endpoints/services/policies in follow-up issues and add endpoint-level isolation tests.

### W14 — INFORMATIONAL — Push registration identifiers are sensitive plaintext data
- **File path:** `backend/database/migrations/2027_01_02_000007_create_push_registrations_table.php`; `docs/05-quality/security-requirements.md`.
- **Relevant column:** `registration_id` varchar(512), alongside `registration_hash`.
- **Explanation:** Storing the raw FCM identifier is required by the approved design for sending, but it must be protected by DB least privilege, encrypted backups, and never logged. This is an operational control to preserve.
- **Evidence:** Schema stores both raw identifier and SHA-256 hash; security requirements explicitly forbid logging registration identifiers.
- **Recommended action:** Ensure future services/logs never emit `registration_id`; restrict DB access and verify backup encryption.

## 11. Merge-readiness verdict

**APPROVED WITH WARNINGS**

Issue #34 integrates cleanly into `backend`, preserves authentication behavior, matches the approved schema specification, and passes the full SQLite test suite (97 tests, 659 assertions). No critical defect requires blocking the merge. The HIGH cross-user ownership gap and MEDIUM verification/rollback warnings must be treated as mandatory follow-ups before implementing endpoints that write notifications, deliveries, or push registrations, and the final merge commit should be confirmed on the target MySQL test database in CI.
