# Testing strategy

The design puts decision logic behind backend classes and a model interface, so most behaviour can be tested quickly without a network or a phone. Backend tests run against MySQL in CI, because uniqueness, locking and cascade behaviour must match production. Android behaviour that depends on the operating system (permissions, notification channels, push) is tested on real devices.

## 1. Test layers

### Backend

| Layer | Tool | Covers | Runs |
|---|---|---|---|
| Unit | PHPUnit | `ConditionDeriver`, feature preparation, label selection, `AlertEvaluator`, `AlertStateMachine`, `NotificationPolicy`, cell calculation, unit conversion, validation bounds | Every commit |
| Model evaluation | Held-out test set (tooling open) | Per-label precision, recall and F1, calibration, regional and seasonal results | Before each model release |
| Feature (API) | Laravel HTTP tests with a MySQL service | Routes, controllers, Form Requests, middleware, policies, JSON structure and error format, token authentication, app-version gate | Every pull request |
| Integration | Laravel HTTP fakes with recorded provider fixtures | Open-Meteo adapters, FCM sender, job-to-service wiring | Every pull request |
| Provider contract check | One real Open-Meteo request, weekly | Detects a changed response format | Scheduled in CI (ASSUMPTION) |
| Database | Migration and constraint tests | Migrations up and down, unique keys, cascade deletes, default rules for a new user | Every pull request |
| Authentication and authorisation | Feature tests | Registration, verification, throttling, token revocation and expiry, ownership of every user-owned endpoint | Every pull request |
| Background jobs | Queue fakes and synchronous runs | Dispatch, retry settings, timeouts, idempotency by running a job twice | Every pull request |
| Notifications | Faked push sender | Eligibility, quiet hours, delivery statuses, invalid registration handling | Every pull request |

### Android app

| Layer | Tool | Covers | Runs |
|---|---|---|---|
| Unit | JUnit | View models, repositories, freshness calculation, error mapping, route parsing | Every pull request |
| API client | JUnit with a mock web server | Headers, error mapping, token clearing on 401, update-required handling | Every pull request |
| UI | Instrumented and Compose UI tests | Screen states (loading, empty, stale, expired, offline, error), forms | Every pull request where an emulator is available |
| Permissions | Instrumented tests and manual device tests | Notification permission flow (denied, denied twice, revoked), approximate location flow, channel disabled | Each release candidate |
| Push | Manual tests on real devices | Registration, delivery in foreground, background, closed and doze states, tap navigation, invalid registration, sign-out | Each release candidate |
| Accessibility | Manual with the platform screen reader | Content descriptions, focus order, touch target size, text scaling | Each release candidate |
| Device matrix | Manual | See section 2 | Each release candidate |
| Release verification | Checklist | Signature, version, checksum, clean install, upgrade over the previous release | Every release |

## 2. Device and platform matrix

The final matrix depends on OD-18. It must include at least:

| Dimension | Coverage |
|---|---|
| Android versions | The minimum supported version, Android 12 (approximate location choice), Android 13 (notification permission) and the latest stable version |
| Device classes | A low-memory, low-cost phone of the kind the intended users own, and a mainstream phone |
| Manufacturers | At least two manufacturers that differ in background-activity restrictions (UNVERIFIED which ones matter for the intended users) |
| Google Play services | One device without Google Play services, if the audience may include such devices, to confirm the documented behaviour |
| Network | Wi-Fi, mobile data, offline, and a slow connection |

## 3. Security testing

Backend checklist follows the OWASP Top 10:2025 (access control first on that list; software supply chain failures and exceptional-condition handling are new categories).

| OWASP area | Climora test |
|---|---|
| Broken access control | Every user-owned endpoint requested as another user must return 404 or 403. Includes notifications, push registrations, rules, location and briefings |
| Security misconfiguration | Production has debug off, `.env` not reachable, only ports 80, 443 and SSH open |
| Software supply chain | `composer audit` clean or reviewed. Android dependency review. Lock files changed only by pull request |
| Cryptographic failures | HTTPS only, tokens hashed, passwords hashed, app token encrypted with a Keystore key |
| Injection | Attempted injection strings in every input produce validation errors |
| Insecure design | Review of cooldown and dedupe rules, and of what an attacker can trigger |
| Authentication failures | Throttling works, reset codes expire and are single use, revoked tokens fail |
| Mishandling of exceptional conditions | Provider failure, database failure and queue stop are exercised on staging |

Category names for items 7 to 9 are given from earlier editions and are UNVERIFIED for 2025.

Android security checks (project checklist, not an adopted standard): no cleartext traffic, no token in logs, backup disabled for token and cache, only declared permissions present, no exported component without a reason, release build is shrunk and signed. Whether to adopt a mobile security verification standard is open (the OWASP mobile standards are the likely candidates, UNVERIFIED in this research).

## 4. Deployment and release verification

After each backend deployment: `/health` returns 200, an API sign-in works, the dashboard endpoint responds, the scheduler heartbeat advances within 2 minutes, the queue heartbeat advances within 10 minutes, a test push reaches a staging phone, the certificate is valid and the previous release is still present for rollback. After each Android release build: see the release checklist in [Release process](../06-delivery/release-process.md#6-release-checklist).

## 5. Responsibilities

| Role | Testing responsibility |
|---|---|
| Android Developer, Backend Developer | Unit and feature tests for their own code in the same pull request. Fixing failures they cause |
| System Architect | Reviews that tests exist for each decision mechanism in the architecture |
| QA Engineer | Owns the test plan, device matrix, release checklist and security checklist. Approves a release. A QA Engineer does not test components they own |
| Software testers | Manual and exploratory tests, defect reports, retests |
| UI/UX Designer | Usability, responsive and accessibility checks on real devices. Fix verification is by another tester, so a designer is not the only check on their own design |
| Data Analyst, AI/ML Engineer | Supply test cases and the model evaluation report |
| Project Lead | Confirms acceptance with the Business Analyst |

## 6. Critical test cases

| ID | Area | Case | Expected |
|---|---|---|---|
| TC-01 | Weather processing | Valid provider payload | One snapshot stored with metric values and a 48 entry forecast |
| TC-02 | Weather processing | Temperature outside range, or missing | Snapshot rejected. Previous snapshot still served |
| TC-03 | Weather processing | Humidity outside range | Field stored as null. Warning logged |
| TC-04 | Weather processing | Same observation fetched twice | One row. Job reports success |
| TC-05 | Recommendations | Fixed synthetic scenarios, including several labels at once (behaviour test, not an accuracy measure) | Features prepared correctly; selected labels rendered; model version stored |
| TC-06 | Recommendations | UV missing | No invented value; behaviour follows OD-30; briefing partial |
| TC-07 | Recommendations | No snapshot, or expired snapshot | No briefing stored. Empty state shown |
| TC-08 | Recommendations | No fabricated values | No item mentions a measurement absent from the snapshot |
| TC-09 | Alert thresholds | Metric just below and exactly at a warning threshold | No warning, then warning. A preventive `info` message may already apply |
| TC-10 | Alert thresholds | User threshold outside the allowed range | 422 and no change |
| TC-11 | Deduplication | Same snapshot evaluated twice | One inbox item |
| TC-12 | Deduplication | Two workers evaluate the same cell at once | One inbox item |
| TC-13 | Hysteresis | Value oscillates between clear value and threshold | One episode, no repeat alerts |
| TC-14 | Cooldown | New episode inside the cooldown | State active, no notification |
| TC-15 | Cooldown | Warning then critical for one condition | Critical notifies despite the warning's cooldown |
| TC-16 | Quiet hours | Window 22:00 to 07:00, times 21:59, 22:00, 06:59 and 07:00 | Push allowed, held, held, allowed |
| TC-17 | Quiet hours | Alert raised during quiet hours and still active afterwards | Inbox item at once, single push after the window |
| TC-18 | Quiet hours | User in another timezone | Window evaluated in the location timezone |
| TC-19 | Notification delivery | FCM accepts the message | Delivery `accepted`. Inbox item exists |
| TC-20 | Notification delivery | FCM reports an invalid registration | Registration inactive. No retry |
| TC-21 | Notification delivery | FCM unavailable | Retries with backoff, then `failed` after 30 minutes. Inbox item unchanged |
| TC-22 | Notification delivery | Push disabled, or no registration | Inbox item with the suppressed reason. No push |
| TC-23 | User data isolation | Another user requests a user's notification, rule, push registration, briefing and location | 404 or 403 every time |
| TC-24 | User data isolation | Delete a user | Every user-owned row removed, tokens revoked. Snapshots remain |
| TC-25 | Authentication | Repeated failed sign-in | Throttled with 429 |
| TC-26 | Authentication | Unverified account calls a data endpoint | 403 `email_unverified`. The app shows the verification screen |
| TC-27 | Authentication | Password reset with a code | All old tokens revoked, new password works, notice sent |
| TC-28 | API failure handling | Provider times out | Job retries, data ages to stale, then the expired state |
| TC-29 | API failure handling | `weather_unavailable` before any snapshot exists | 503 with the documented code. The app shows the preparing state |
| TC-30 | Location | Coordinates outside range, or 0,0 | 422 |
| TC-31 | Location | Change location while an alert is active | State cleared silently, briefing regenerated |
| TC-32 | Offline behaviour | Open the app without network after a successful session | Cached screens with their age and an offline marker. After sign-out nothing is cached |
| TC-33 | Notification permission | Deny the Android 13 permission prompt, then deny again | No push shown. Settings explains how to allow. Alerts still reach the inbox |
| TC-34 | Sign out | Sign out | Token revoked and push registration removed on the server. Local data cleared |
| TC-35 | App version | Send a request with a version below the minimum | 426 `app_update_required`. The app shows the blocking update screen |
| TC-36 | Location permission | Grant approximate location only | Location saved at the stored precision. No other location permission is requested |
| TC-37 | Token expiry | Expired or revoked token | 401. Token and cache cleared. Sign-in shown |
| TC-38 | Push in power-saving state | Send a critical alert to a dozing phone | The notification appears promptly on a real device (manual) |
| TC-39 | Recommendations | Model fails or returns incomplete output | `503 briefing_unavailable`, failed record, no rule-generated advice |
| TC-40 | Authentication | Expired, used, replaced or unknown code, and a fifth wrong attempt | Same `422 invalid_or_expired_code`. The counter survives failed requests |
| TC-41 | Authentication | Parallel code submissions, and parallel sign-in and reset, on MySQL | One success only. No token issued with the old password |
| TC-42 | Authentication | Passwords of 7 and 8 characters | 7 rejected without using a code attempt. 8 accepted |
| TC-40 | Recommendations | Language layer off or failing | Briefing complete from templates |
| TC-41 | Recommendations and alerts | Alert active while no related label is selected | Both shown; no text claims conditions are safe |
| TC-42 | Recommendations | Valid prediction with no label | Notice states this is not an all-clear |
| TC-43 | API | Missing past briefing versus recorded failure | 404 and 503 respectively |
| TC-44 | Confidentiality | Inspect every response, the export and push payloads | No score, probability, confidence or model version |
| TC-45 | Alerts | Morning forecast of afternoon heat or rain | One `prepare` message with hedged wording |
| TC-46 | Alerts | Condition arrives | One `act` message suited to the time |
| TC-47 | Alerts | Unchanged forecast over several snapshots | No repeat |
| TC-48 | Alerts | Forecast changes materially, or condition withdrawn | Earlier item superseded; no all-clear |
| TC-49 | Alerts | Held in quiet hours, then expired or time of day changed | Not sent, or re-composed |
| TC-50 | Alerts | Stale data | Nothing new; app shows alerting paused |

## 7. Acceptance criteria by module

| Module | Accepted when |
|---|---|
| Home Dashboard | HD-01 to HD-08 pass. It renders from stored data with no provider call. Freshness and every empty and error state display correctly. Works offline from cache |
| Daily Briefing | DB-01 to DB-04, DB-06, DB-07 and TC-39 to TC-44 pass. The model evaluation report is approved against agreed criteria |
| Smart Alerts | SA-01 to SA-11 pass. TC-09 to TC-22, TC-33, TC-34, TC-38 and TC-45 to TC-50 pass. Advice templates are reviewed. A 24 hour simulation shows no duplicates or cooldown violations |
| My Environment | ME-01 and ME-02 pass. Air quality is labelled as modelled and never triggers an alert |
| Settings | ST-01 to ST-06 pass. Export and deletion work and remove data as specified |
| Android app | AP-01 to AP-04 pass on the device matrix. Permission flows behave as in [Notification system](../03-technical-specs/notification-system.md#9-behaviour-in-each-situation) |
| Whole system | The security checklist, deployment verification and release checklist pass on staging |
