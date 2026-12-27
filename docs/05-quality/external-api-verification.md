# External API Verification Report

## Document Information

| Item             | Details                                     |
| ---------------- | ------------------------------------------- |
| Project          | Climora                                     |
| GitHub Issue     | Issue #4 - Verify External API Integrations |
| Document Version | 1.0                                         |
| Document Status  | Working Draft                               |
| Prepared By      | Backend Lead                                |
| Date Created     | 26 December 2026                            |

---

## 1. Introduction

This document records the verification of external services and integrations required by the Climora project.

The purpose of this verification is to determine whether the selected external services, APIs and supporting packages are compatible with the project's technical architecture and can support the required application features.

The report will contain the tests performed, observations, results, limitations and recommendations identified during the verification process.

## 2. Objectives

The objectives of this verification exercise are to:

1. Verify communication with the Open-Meteo weather API.
2. Examine the compatibility of required backend packages with Laravel 13.
3. Verify Firebase Cloud Messaging integration requirements.
4. Coordinate backend and Android notification testing.
5. Investigate suitable sources for Nigerian places and location data.
6. Record technical issues, limitations and recommendations.

## 3. Scope of Verification

This exercise covers the following areas:

| Area                     | Verification Focus                                              |
| ------------------------ | --------------------------------------------------------------- |
| Open-Meteo API           | API availability, response structure and weather data retrieval |
| Laravel 13               | Package compatibility and integration requirements              |
| Firebase Cloud Messaging | Authentication, message sending and notification delivery       |
| Android Firebase         | Device registration and notification reception                  |
| Nigerian Location Data   | Availability, coverage and suitability of places data           |

## 4. Verification Status Definitions

The following status labels will be used throughout this report:

| Status         | Meaning                                                 |
| -------------- | ------------------------------------------------------- |
| PASS           | Successfully tested and supported by evidence           |
| FAIL           | Tested but did not work as expected                     |
| PARTIAL        | Some requirements passed while others remain unresolved |
| UNVERIFIED     | Testing has not yet been completed                      |
| NOT APPLICABLE | The test does not apply to the component                |

---

## 5. Testing Environment

This section identifies the project's approved development requirements and the testing methods that will be used during external integration verification.

### 5.1 Development Environment

The following requirements and supported environments are documented in the Climora backend setup guide and project documentation.

| Component                  | Project Requirement              | Purpose                          |
| -------------------------- | -------------------------------- | -------------------------------- |
| Operating System           | Windows 10/11, macOS or Ubuntu   | Backend development environment  |
| Code Editor                | Visual Studio Code (editor used) | Source code editing              |
| Backend Framework          | Laravel 13                       | Backend application              |
| Backend Language           | PHP 8.4.1 or later               | Server-side development          |
| Dependency Manager         | Composer 2                       | PHP dependency management        |
| Database                   | MySQL 8.4                        | Application database             |
| JavaScript Runtime         | Node.js 24                       | Frontend asset tooling           |
| JavaScript Package Manager | npm                              | JavaScript dependency management |
| Version Control            | Git and GitHub                   | Source code management           |
| Weather Provider           | Open-Meteo Forecast API          | Weather data retrieval           |
| Optional Weather Provider  | Open-Meteo Air Quality API       | Air quality data                 |
| Push Notification Service  | Firebase Cloud Messaging         | Android push notifications       |

Actual installed software versions will be recorded when the verification environment is checked.

### 5.2 Testing Tools and Methods

The project testing strategy specifies the following methods:

| Testing Area              | Tool or Method                                    | Purpose                                                           |
| ------------------------- | ------------------------------------------------- | ----------------------------------------------------------------- |
| Backend Unit Tests        | PHPUnit                                           | Test individual backend classes and business rules                |
| Backend Feature Tests     | Laravel HTTP Tests                                | Test API routes, controllers, validation and authentication       |
| Integration Tests         | Laravel HTTP Fakes and recorded provider fixtures | Test external service adapters without depending on live services |
| Provider Contract Testing | Real Open-Meteo API request                       | Detect changes in the provider response structure                 |
| Database Testing          | MySQL in CI and SQLite in-memory locally          | Verify database operations and constraints                        |
| Android Testing           | JUnit and real-device testing                     | Verify mobile application behaviour and push notifications        |

The scheduled real Open-Meteo provider check is identified as an assumption in the existing testing strategy and must be confirmed during implementation.

### 5.3 Testing Approach

Each integration will be examined independently before its results are recorded.

The verification process will include:

1. Checking the relevant configuration and dependencies.
2. Performing the required API or integration tests.
3. Examining returned responses and error messages.
4. Testing expected behaviour when an external service is unavailable.
5. Recording screenshots, logs, test results and other supporting evidence.
6. Assigning a verification status based on the actual findings.

Backend automated tests should use provider fixtures or HTTP fakes where appropriate. Live provider requests should be used for the relevant provider contract checks.

Android notification behaviour that depends on the operating system must also be checked on real devices.

No integration will be marked as passed solely because its package has been installed or its configuration has been created.

---

## 6. Open-Meteo API Verification

### 6.1 Purpose

Open-Meteo is the approved external weather provider for Climora under ADR-10.

The backend uses the Open-Meteo Forecast API to retrieve current weather conditions and a 48-hour hourly forecast for each active location cell.

The Open-Meteo Air Quality API is an optional integration used to retrieve modelled air-quality information.

All provider requests must be handled by backend adapters. The Android application must not communicate directly with Open-Meteo.

### 6.2 Approved Integration Requirements

| Requirement       | Expected Behaviour                                  |
| ----------------- | --------------------------------------------------- |
| Weather provider  | Open-Meteo Forecast API                             |
| Optional provider | Open-Meteo Air Quality API                          |
| Request location  | Centre coordinates of the location cell             |
| Weather data      | Current conditions and 48-hour hourly forecast      |
| Units             | Metric                                              |
| Time format       | UTC timestamps                                      |
| Data validation   | Provider responses validated before storage         |
| Attribution       | Open-Meteo credit displayed on relevant screens     |
| API credentials   | No API key required on the free non-commercial tier |

The exact provider parameter names must be confirmed against the Open-Meteo documentation during implementation.

### 6.3 Forecast API Verification Checklist

| Test ID | Verification Activity                          | Expected Result                                                | Status     | Observation                                                                                                                                                          |
| ------- | ---------------------------------------------- | -------------------------------------------------------------- | ---------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| OM-01   | Verify Forecast API accessibility              | A valid request receives a successful response                 | PASS       | All 11 direct API requests returned usable JSON responses.                                                                                                           |
| OM-02   | Send a request using location-cell coordinates | Weather data corresponds to the requested cell                 | PARTIAL    | All 11 coordinate requests returned weather data. Exact location-cell mapping and village coordinate accuracy remain unverified.                                     |
| OM-03   | Verify current weather fields                  | Required current weather measurements are returned             | PARTIAL    | Temperature, apparent temperature, humidity, precipitation, wind speed and weather code were returned. Wind gusts, UV index and day/night indicator were not tested. |
| OM-04   | Verify the hourly forecast                     | 48 hourly forecast entries are available                       | PASS       | Each of the 11 responses contained 48 hourly records. Only temperature and precipitation probability were requested for the hourly data.                             |
| OM-05   | Verify metric units and UTC timestamps         | Returned data follows the approved format                      | PARTIAL    | Metric units were returned. Africa/Lagos local timestamps were observed; UTC timestamp handling remains unverified.                                                  |
| OM-06   | Verify provider response validation            | Invalid or implausible measurements are rejected appropriately | NOT TESTED | Backend response validation was not tested.                                                                                                                          |
| OM-07   | Test incomplete provider responses             | Missing optional measurements are handled as specified         | NOT TESTED | Application handling of missing provider fields was not tested.                                                                                                      |
| OM-08   | Test provider timeout and network failure      | The last valid snapshot remains available                      | NOT TESTED | Timeout and network failure scenarios were not tested.                                                                                                               |
| OM-09   | Test HTTP 429 and server errors                | Provider failures follow the documented retry strategy         | NOT TESTED | Rate-limit and server-error handling were not tested.                                                                                                                |
| OM-10   | Verify weather data storage                    | Valid readings are stored without creating duplicate snapshots | NOT TESTED | Database storage through the Laravel backend was not tested.                                                                                                         |

**Verification scope:** The PASS results above relate only to direct Open-Meteo API requests made using PowerShell. They do not establish successful integration with the Climora Laravel backend.

### 6.4 Weather Data Requirements

The following weather information is specified for the integration:

**Current conditions:**

- Temperature.
- Apparent temperature.
- Relative humidity.
- Precipitation.
- Wind speed and gusts.
- UV index.
- Weather code.
- Day or night indicator.

**Hourly forecast:**

- The same weather measurements where applicable.
- Precipitation probability.
- 48 hourly forecast entries.

The backend must validate measurements before storing them. The current data-architecture specification identifies `observed_at` and `temperature_c` as required fields. Temperature must be within -60°C to 60°C; the observation timestamp must not be more than 15 minutes in the future or older than three hours. An invalid humidity value is stored as null and a warning is logged.

A missing optional measurement may be stored as null. A missing or invalid required measurement must cause the affected snapshot to be rejected according to the project's validation rules.

### 6.5 Provider Failure Handling

The integration specification defines the following behaviour:

| Condition                      | Expected Backend Behaviour                                                          |
| ------------------------------ | ----------------------------------------------------------------------------------- |
| Timeout or network error       | Keep the last valid snapshot and retry                                              |
| HTTP 429                       | Release the job using the provider retry delay, or five minutes if none is provided |
| HTTP 5xx                       | Retry using the configured backoff                                                  |
| Other HTTP 4xx                 | Log the error without retrying the same request                                     |
| Invalid or implausible payload | Reject the snapshot and log a warning                                               |
| Missing optional fields        | Store null values and allow a partial briefing                                      |
| All retry attempts exhausted   | Record the failed job and allow data to become stale or expired                     |

The integration specification does not define a single fixed retry count for every Open-Meteo failure. HTTP 429 responses use the provider's retry delay, or five minutes when no delay is supplied; HTTP 5xx responses use the configured backoff. Network and timeout failures retain the last valid snapshot and are retried. The configured backoff and the behaviour when attempts are exhausted must be confirmed in implementation tests.

### 6.6 Optional Air Quality Verification

The Open-Meteo Air Quality API is an optional service.

The verification will examine:

- Availability of the global air-quality dataset.
- Availability of the required air-quality measurements.
- Model name and grid-size information.
- Handling of missing or unavailable air-quality data.
- Behaviour when the air-quality provider fails.

Air quality must remain optional. Its failure must not prevent weather retrieval or affect weather-related alerts.

The global CAMS dataset is approximately 0.4 degrees in resolution, with roughly 45 km grid spacing and three-hourly data. It must be presented as modelled air-quality information rather than direct local sensor measurements.

### 6.7 Provider Terms and Limitations

The existing external-services documentation records the following:

| Item                       | Documented Information          |
| -------------------------- | ------------------------------- |
| API key                    | Not required on the free tier   |
| Free-tier usage            | Non-commercial use              |
| Daily allowance            | Fewer than 10,000 calls per day |
| Hourly allowance           | 5,000 calls per hour            |
| Per-minute allowance       | 600 calls per minute            |
| Monthly allowance          | 300,000 calls per month         |
| Attribution                | CC BY 4.0 credit required       |
| Nigerian forecast accuracy | UNVERIFIED                      |
| Service-level guarantee    | UNVERIFIED                      |

These provider terms and limits are documented as verified in the existing external-services specification. This report does not claim that live backend integration has already passed.

### 6.8 Findings

| Item                             | Findings                                                                                                                                    |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Provider accessibility           | Direct API requests returned usable JSON responses for all 11 tested locations.                                                             |
| Current weather retrieval        | Six requested current weather measurements were returned across the test locations. Full required field coverage remains incomplete.        |
| 48-hour forecast retrieval       | Each response contained 48 hourly forecast records.                                                                                         |
| Metric units and UTC timestamps  | Metric units were confirmed. Responses used Africa/Lagos local timestamps; UTC handling remains unverified.                                 |
| Backend response validation      | Not tested.                                                                                                                                 |
| Snapshot storage                 | Not tested.                                                                                                                                 |
| Provider failure handling        | Not tested.                                                                                                                                 |
| Location coordinate accuracy     | Returned forecast coordinates were available, but the accuracy of supplied village and community coordinates requires further verification. |
| Nigerian forecast accuracy       | UNVERIFIED.                                                                                                                                 |
| Optional air-quality integration | Not tested.                                                                                                                                 |

The direct API verification demonstrated that Open-Meteo can return usable forecast data for the 11 supplied coordinate requests. However, complete weather-field coverage and application-level integration remain outstanding.

The Baizare, Kaduna coordinates require particular attention before being used as a confirmed location reference.

### 6.9 Evidence

The direct API verification evidence is stored in the following locations:

**Detailed verification report:**

`docs/05-quality/open-meteo-verification-results.md`

**Raw API response evidence:**

`docs/05-quality/evidence/open-meteo/`

The evidence directory contains 11 JSON response files:

- `abuja.json`
- `akaka-remo-ogun.json`
- `awomukwu-abia.json`
- `baizare-kaduna.json`
- `lagos.json`
- `mkpanak-ibeno-akwa-ibom.json`
- `okopedi-okobo-akwa-ibom.json`
- `port-harcourt.json`
- `sokoto.json`
- `ugwuoba-enugu.json`
- `uyo-akwa-ibom.json`

These files provide evidence of direct provider responses and returned forecast data.

**Evidence limitations:** Backend adapter tests, response validation, snapshot storage, provider failure handling, retry logs, UTC conversion and Air Quality API tests remain outstanding.

**Evidence Reference:** `open-meteo-verification-results.md` and `evidence/open-meteo/`.

## 7. Firebase Cloud Messaging (FCM) Verification

### 7.1 Purpose

Firebase Cloud Messaging (FCM) is the approved push notification delivery service for Climora.

The backend uses the FCM HTTP v1 API to send high-priority data messages to registered Android installations.

Push delivery is best-effort. The notification inbox stored in the database remains the authoritative record of notifications. Climora does not guarantee that every push message will be delivered or displayed.

### 7.2 Approved Integration Requirements

| Requirement            | Expected Behaviour                                             |
| ---------------------- | -------------------------------------------------------------- |
| Push service           | Firebase Cloud Messaging                                       |
| Backend sending method | FCM HTTP v1 API                                                |
| Message type           | High-priority data messages                                    |
| Push registration      | Stored in push_registrations.registration_id                   |
| Registration endpoint  | PUT /api/v1/push-registration                                  |
| Registration storage   | Identifier stored using a hash                                 |
| Notification record    | Database inbox remains authoritative                           |
| Push delivery          | Best-effort                                                    |
| Firebase environments  | Separate development, staging and production projects          |
| Server credentials     | Stored outside the web root                                    |
| Android configuration  | Injected per build variant and kept out of public repositories |

### 7.3 Backend Verification Checklist

| Test ID | Verification Activity                 | Expected Result                                                                                    | Status     |
| ------- | ------------------------------------- | -------------------------------------------------------------------------------------------------- | ---------- |
| FCM-01  | Verify Firebase project configuration | Separate development, staging and production projects are available                                | UNVERIFIED |
| FCM-02  | Examine service account credentials   | Backend credentials are securely stored outside the web root                                       | UNVERIFIED |
| FCM-03  | Verify service account authentication | Backend can authenticate with Firebase securely                                                    | UNVERIFIED |
| FCM-04  | Verify FCM HTTP v1 communication      | Backend can submit a valid message request                                                         | UNVERIFIED |
| FCM-05  | Verify notification payload structure | Required data message fields are included                                                          | UNVERIFIED |
| FCM-06  | Test successful message submission    | FCM accepts a valid message                                                                        | UNVERIFIED |
| FCM-07  | Test invalid registration handling    | Invalid registrations are deactivated without retry                                                | UNVERIFIED |
| FCM-08  | Test temporary provider failures      | Initial send plus up to three retries at 1, 5 and 15 minutes, bounded by 30 minutes after creation | UNVERIFIED |
| FCM-09  | Verify delivery status recording      | Pending, accepted, failed, invalid registration and skipped statuses are recorded correctly        | UNVERIFIED |
| FCM-10  | Verify message privacy                | Payload contains no coordinates, email addresses or place names                                    | UNVERIFIED |

### 7.4 Push Registration Verification

Climora uses the term push registration to describe the Firebase installation identifier used to identify an app installation. The Android verification must cover the Firebase registration flow, including the SDK's `register` and `onRegistered` handling, and confirm how the current installation identifier is obtained and delivered to the backend. The exact calls and fields remain subject to the Phase 1 Firebase investigation identified in OD-06; this report does not treat the SDK flow as implemented or verified.

The documented registration endpoint is:

PUT /api/v1/push-registration

The verification will examine the following behaviour:

| Test ID | Verification Activity                     | Expected Result                                                                  | Status     |
| ------- | ----------------------------------------- | -------------------------------------------------------------------------------- | ---------- |
| REG-01  | Verify Firebase installation registration | The `register` / `onRegistered` flow obtains the current installation identifier | UNVERIFIED |
| REG-02  | Submit registration to the backend        | Backend receives the identifier, app version and notification-enabled state      | UNVERIFIED |
| REG-03  | Verify registration storage               | Registration is upserted using the identifier hash                               | UNVERIFIED |
| REG-04  | Test repeated registration                | Existing registration is updated rather than duplicated                          | UNVERIFIED |
| REG-05  | Test registration refresh                 | Changed or outdated registrations are submitted again                            | UNVERIFIED |
| REG-06  | Test sign-out behaviour                   | Registration is deleted from the server before local data is cleared             | UNVERIFIED |
| REG-07  | Test invalid registration response        | Registration is deactivated and delivery is not retried                          | UNVERIFIED |

The backend must also verify that registration and removal requests belong to the authenticated user and installation. The app should obtain the current Firebase installation identifier on launch and submit it when it has changed or its last confirmation is old. The Android verification must cover the documented `register` / `onRegistered` registration-change flow; the exact SDK calls remain subject to the Phase 1 Firebase investigation and must not be treated as verified in advance. The registration request includes the identifier, app version and current notification-enabled state. Registration is an upsert keyed by a hash of the identifier. Sign-out removes the server-side registration before local data is cleared, and the API specification defines `DELETE /api/v1/push-registration` for removal. The specification also distinguishes Firebase's 270-day inactive-registration expiry from the application's own cleanup rule: registrations inactive for 30 days are removed by the pruning command. These lifecycle rules require implementation and scheduled-job verification.

### 7.5 Notification Message Format

Climora specifies high-priority data messages. The Android application constructs the visible notification itself.

The documented message fields are:

| Field             | Description                                                                               |
| ----------------- | ----------------------------------------------------------------------------------------- |
| `type`            | Notification type, currently `alert`                                                      |
| `notification_id` | Identifier of the inbox notification                                                      |
| `severity`        | `info`, `warning` or `critical`                                                           |
| `title`, `body`   | Text already rendered in the user's units; must not contain a place name or personal data |
| `tag`             | Stable replacement tag used to replace an earlier notification with newer advice          |
| `phase`           | `prepare` or `act`                                                                        |
| `valid_until`     | Time at which the message expires                                                         |
| `route`           | Internal application destination, such as `alerts/42`; unknown routes are ignored         |

The message is a high-priority data message. The Android application constructs the visible notification itself and selects the channel from the severity. The documented TTL is two hours or until `valid_until`, whichever is sooner; the two-hour value is an assumption in the notification specification and must be confirmed during implementation and testing. The inbox remains the authoritative record even after the push message expires.

The payload must not contain the user's coordinates, email address or place name. The Android application must ignore unknown message types, and unknown navigation routes must not open arbitrary destinations.

### 7.6 Android Verification Checklist

| Test ID | Verification Activity                              | Expected Result                                                                                                 | Status     |
| ------- | -------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- | ---------- |
| AND-01  | Verify Firebase Android configuration              | Android app identifies the correct Firebase project                                                             | UNVERIFIED |
| AND-02  | Verify push registration generation                | Firebase SDK provides the required registration identifier                                                      | UNVERIFIED |
| AND-03  | Test Android 13+ notification permission           | Permission is requested following the user's action                                                             | UNVERIFIED |
| AND-04  | Test notification channels                         | Critical, warning and information channels are created                                                          | UNVERIFIED |
| AND-05  | Test foreground message reception                  | Inbox refresh and in-app banner are displayed                                                                   | UNVERIFIED |
| AND-06  | Test background and swiped-away message reception  | App builds the visible notification using the appropriate channel under normal background conditions            | UNVERIFIED |
| AND-07  | Test notification tap navigation                   | Notification opens the correct internal destination                                                             | UNVERIFIED |
| AND-08  | Test permission revocation                         | App reports notifications as disabled                                                                           | UNVERIFIED |
| AND-09  | Test registration changes                          | Updated registration is submitted to the backend                                                                | UNVERIFIED |
| AND-10  | Test sign-out                                      | Server registration is removed                                                                                  | UNVERIFIED |
| AND-11  | Test Doze, battery-saving and force-stop behaviour | Notification behaviour is examined separately under each device state, including after the app is force-stopped | UNVERIFIED |

### 7.7 Notification Delivery and Failure Handling

The following behaviour is specified by Climora:

| Condition                                     | Expected Behaviour                                                                                       |
| --------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| FCM accepts a message                         | Delivery status becomes accepted                                                                         |
| Registration is invalid                       | Registration is deactivated without retry                                                                |
| Temporary FCM failure                         | Retry with backoff of 1, 5 and 15 minutes                                                                |
| Retry period exhausted                        | Delivery is marked failed                                                                                |
| Device is offline                             | FCM may hold the message until its time-to-live expires                                                  |
| Notification permission is denied             | Push is disabled, but inbox notifications remain available                                               |
| Quiet hours apply                             | Push is held for later release where applicable                                                          |
| App is in the foreground                      | Inbox refresh and in-app banner                                                                          |
| App is in the background or swiped away       | Android messaging service builds the visible notification under normal background conditions             |
| App is force-stopped through Android settings | Push delivery is not assumed to work until the app is manually reopened; behaviour requires verification |
| App is reopened after force-stop              | Registration and notification reception are checked again                                                |

The documented schedule means one initial send followed by up to three retry attempts, after 1, 5 and 15 minutes respectively. The retry window ends 30 minutes after the notification was created; a retry is not sent if it would fall outside that window. This count and stopping rule are implementation assumptions in the notification specification and must be confirmed during testing.

The notification time-to-live is two hours or until `valid_until`, whichever occurs first. The two-hour duration is recorded as an assumption in the existing specification.

An accepted FCM response does not prove that the Android device displayed the notification.

### 7.8 Findings

The initial backend inspection identified the following results. These findings are based on the Laravel application files, routes, migrations, dependencies and scheduling configuration examined during this verification.

| Item                                   | Finding                                                                                                                                                 | Status                                |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------- |
| Laravel environment                    | PHP 8.4.29 and Laravel 13 dependencies were present. Composer platform requirements passed.                                                             | VERIFIED                              |
| Firebase package compatibility         | A Composer dry-run successfully resolved `kreait/laravel-firebase` 7.3.0 and its dependencies without reported security advisories.                     | VERIFIED (DEPENDENCY RESOLUTION ONLY) |
| Firebase package installation          | The Firebase package was not installed in the project.                                                                                                  | NOT IMPLEMENTED                       |
| Firebase project configuration         | No development, staging or production Firebase project configuration was verified.                                                                      | UNVERIFIED                            |
| Backend service account authentication | No service account authentication test was performed.                                                                                                   | UNVERIFIED                            |
| FCM HTTP v1 communication              | No actual FCM message submission was performed.                                                                                                         | UNVERIFIED                            |
| Push registration endpoint             | No `PUT /api/v1/push-registration` endpoint was found in the inspected API routes.                                                                      | NOT FOUND                             |
| Registration database storage          | No push-registration migration was found in the inspected database migrations.                                                                          | NOT FOUND                             |
| FCM sending service                    | No Firebase or FCM sending service was found in the inspected application PHP files.                                                                    | NOT FOUND                             |
| Registration lifecycle                 | Registration, refresh and removal handlers were not found in the inspected backend application.                                                         | NOT FOUND                             |
| Notification retry handling            | No FCM-specific retry implementation or notification job was found in the inspected application files.                                                  | NOT FOUND                             |
| Scheduled registration cleanup         | The inspected console schedule contained only the daily Sanctum expired-token pruning command. No notification-registration cleanup schedule was found. | NOT FOUND                             |
| Queue configuration                    | Laravel database queue support was configured, but no FCM-specific queue job was identified.                                                            | VERIFIED (GENERAL QUEUE SUPPORT ONLY) |
| Android notification reception         | The Android application source was not present in the repository during inspection.                                                                     | UNVERIFIED                            |
| Actual push delivery                   | No end-to-end notification delivery test was performed.                                                                                                 | UNVERIFIED                            |

The Composer dry-run demonstrated that the tested Firebase package dependency set could be resolved against the existing project requirements. It did not install the package or establish that Firebase authentication, message submission or notification delivery was operational.

The backend route inspection found only the authenticated `/user` endpoint. The inspected migrations and application PHP files did not contain push-registration storage, an FCM sending service or related notification handlers.

The notification module contained only a `.gitkeep` placeholder. The inspected console schedule contained the daily `sanctum:prune-expired --hours=24` command, which handles expired Sanctum authentication tokens rather than Climora push registrations.

The repository README also indicated that the Android project had not yet been added. Consequently, Android-side Firebase compatibility, registration callbacks, notification permissions, channels and message reception could not be tested.

These findings indicate that the FCM integration requirements are documented, but an operational integration was not demonstrated by the inspected repository.

### 7.9 Evidence

The following inspection activities were performed:

| Evidence ID | Inspection Activity                                                                | Result                                                                                 |
| ----------- | ---------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| EV-FCM-01   | Inspected `backend/routes/api.php`                                                 | Only the authenticated `/user` route was present.                                      |
| EV-FCM-02   | Searched database migrations for notification and registration-related fields      | No matching push-registration migration was found.                                     |
| EV-FCM-03   | Searched backend application PHP files for Firebase and FCM references             | No matching implementation was found.                                                  |
| EV-FCM-04   | Inspected `backend/config/queue.php`                                               | Laravel queue connections were configured; no FCM-specific processing was established. |
| EV-FCM-05   | Inspected `backend/routes/console.php`                                             | Only daily Sanctum expired-token pruning was scheduled.                                |
| EV-FCM-06   | Searched backend application directories for notification jobs                     | No notification job files were found.                                                  |
| EV-FCM-07   | Searched backend tests for Firebase, FCM, notification and registration references | No matching tests were found.                                                          |
| EV-FCM-08   | Checked Composer dependency resolution using a Firebase package dry-run            | Dependency resolution succeeded without installing the package.                        |
| EV-FCM-09   | Inspected the repository structure and README                                      | Android application source was not present in the repository.                          |

**Evidence Reference:** PowerShell inspection results and Composer dry-run output collected during the Issue #4 FCM verification.

**Verification Limitation:** The findings describe the repository state and files inspected at the time of verification. They do not establish that Firebase services are unavailable or incompatible with Laravel 13. Actual Firebase authentication, HTTP v1 communication, Android compatibility and end-to-end push delivery remain unverified.

---

## 8. Laravel 13 and Backend Dependency Compatibility

### 8.1 Purpose

This section examines whether the backend framework, PHP version, database and supporting Composer dependencies meet Climora's documented technical requirements.

It also identifies dependencies that require additional compatibility testing before the external integrations can be implemented.

### 8.2 Documented Backend Requirements

The supplied backend configuration specifies the following requirements:

| Component               | Documented Requirement                     |
| ----------------------- | ------------------------------------------ |
| Backend framework       | Laravel 13 (`^13.17` in composer.json)     |
| PHP                     | 8.4.1 or later                             |
| Dependency manager      | Composer 2                                 |
| Database                | MySQL 8.4                                  |
| Authentication          | Laravel Sanctum `^4.0`                     |
| Testing framework       | PHPUnit `^12.5.12`                         |
| Development environment | Windows 10/11, macOS or Ubuntu Linux       |
| API architecture        | JSON over HTTPS, versioned under `/api/v1` |

OD-08 records the operating-system PHP availability decision: PHP 8.4 if packaged by the chosen operating system, otherwise PHP 8.3, both described there as being within Laravel 13's supported range. However, the current backend Composer configuration and lock file specify PHP ^8.4.1 as the platform requirement. The current dependency set should therefore be installed and tested with PHP 8.4.1 or later. The difference between OD-08 and the locked Composer requirement remains an item for the team to reconcile; ADR-14 is unrelated to the PHP version.

### 8.3 Composer Dependency Review

The supplied `backend/composer.json` was examined to identify the framework and supporting packages.

| Package              | Declared Version | Purpose                          |
| -------------------- | ---------------- | -------------------------------- |
| laravel/framework    | ^13.17           | Backend framework                |
| laravel/sanctum      | ^4.0             | API authentication               |
| laravel/tinker       | ^3.0             | Laravel command-line interaction |
| phpunit/phpunit      | ^12.5.12         | Automated testing                |
| laravel/pint         | ^1.27            | Code formatting                  |
| mockery/mockery      | ^1.6             | Test mocking                     |
| fakerphp/faker       | ^1.23            | Test data generation             |
| laravel/pail         | ^1.2.5           | Development dependency           |
| laravel/pao          | ^1.0.6           | Development dependency           |
| nunomaduro/collision | ^8.6             | Development dependency           |

The supplied Composer configuration does not currently declare a Firebase server-side package.

### 8.4 Compatibility Verification Checklist

| Test ID | Verification Activity                             | Expected Result                                                          | Status     |
| ------- | ------------------------------------------------- | ------------------------------------------------------------------------ | ---------- |
| DEP-01  | Verify PHP version                                | PHP 8.4.1 or later is available                                          | UNVERIFIED |
| DEP-02  | Verify Composer version                           | Composer 2 is available                                                  | UNVERIFIED |
| DEP-03  | Verify Laravel installation                       | Laravel 13 is installed successfully                                     | UNVERIFIED |
| DEP-04  | Verify Composer dependency installation           | Required packages install without dependency conflicts                   | UNVERIFIED |
| DEP-05  | Verify Sanctum compatibility                      | Sanctum authentication works with Laravel 13                             | UNVERIFIED |
| DEP-06  | Verify PHPUnit compatibility                      | PHPUnit tests execute successfully                                       | UNVERIFIED |
| DEP-07  | Verify MySQL connection                           | Backend connects successfully to MySQL 8.4                               | UNVERIFIED |
| DEP-08  | Verify SQLite test configuration                  | Automated tests can use an in-memory SQLite database                     | UNVERIFIED |
| DEP-09  | Verify MySQL test configuration                   | MySQL-specific test suite executes successfully                          | UNVERIFIED |
| DEP-10  | Investigate Firebase server package compatibility | A suitable package works with Laravel 13 and PHP 8.4.1 or later          | UNVERIFIED |
| DEP-11  | Verify direct HTTP fallback                       | Backend can communicate with FCM HTTP v1 without an incompatible package | UNVERIFIED |

### 8.5 Firebase Package Compatibility

The architecture decision record identifies Firebase server-library compatibility with Laravel 13 as an open investigation.

The project allows two implementation approaches:

1. Use a Firebase server-side library if its compatibility with Laravel 13 and the required PHP version is confirmed.
2. Use direct HTTP requests to the Firebase Cloud Messaging HTTP v1 API if a suitable compatible library is unavailable.

The choice must be based on compatibility testing rather than assuming that an existing package supports the current framework version.

### 8.6 Database Compatibility

MySQL 8.4 is the documented database choice for Climora.

The supplied PHPUnit configuration also defines two testing environments:

- SQLite in-memory configuration for the regular automated test suite.
- MySQL configuration for database-specific testing.

The minimum MySQL version required by Laravel 13 remains an item for confirmation in the project's technical documentation.

### 8.7 Findings

| Item                              | Finding                                                            |
| --------------------------------- | ------------------------------------------------------------------ |
| Laravel framework requirement     | Laravel 13                                                         |
| PHP requirement                   | 8.4.1 or later                                                     |
| Composer dependency configuration | Available in supplied backend snapshot                             |
| Sanctum dependency                | Declared in composer.json                                          |
| PHPUnit dependency                | Declared in composer.json                                          |
| MySQL database requirement        | MySQL 8.4                                                          |
| SQLite testing configuration      | Present in supplied snapshot                                       |
| MySQL testing configuration       | Present in supplied snapshot                                       |
| Firebase server package           | Not declared in supplied composer.json                             |
| Firebase package compatibility    | Pending investigation                                              |
| Direct HTTP fallback              | Documented as an alternative; implementation requires verification |

### 8.8 Evidence

Supporting evidence should include:

- Output of `php -v`.
- Output of `composer --version`.
- Output of `php artisan --version`.
- Successful Composer dependency installation.
- Composer dependency information.
- PHPUnit test results.
- MySQL connection and migration results.
- Results of the Firebase package compatibility investigation.

Evidence Reference: Pending verification.

---

## 9. Nigerian Places and Location Data Verification

### 9.1 Purpose

This section examines the location data requirements for Climora, with particular attention to Nigerian places, manual location selection and the handling of approximate device location.

Location data is important because Climora uses a saved location to obtain weather information and generate relevant alerts and recommendations.

### 9.2 Documented Location Requirements

The architecture and technical documentation specify the following:

| Requirement                | Documented Behaviour                                                             |
| -------------------------- | -------------------------------------------------------------------------------- |
| Location module            | Backend Location module                                                          |
| Manual location endpoint   | `GET /api/v1/places`                                                             |
| Places coverage            | Nigerian places                                                                  |
| Places data source         | Bundled list or external geocoding provider                                      |
| Source selection           | Open decision OD-04                                                              |
| Device location permission | Approximate location only                                                        |
| Location request           | One-shot request when the user chooses Use my location                           |
| Coordinate handling        | Android rounds coordinates to two decimal places; server rounds them again       |
| Location cell              | Climora uses 0.1-degree cells                                                    |
| Timezone                   | Device timezone name is sent with the location                                   |
| Geocoder failure           | Phone location can be used as an alternative if a geocoder is selected and fails |

### 9.3 Places Data Source Investigation

The project has not yet selected the source for Nigerian place names and search results.

The two documented options are:

1. A bundled list of Nigerian places maintained within the project.
2. An external geocoding provider that supplies place search results.

The selected approach must support the same documented endpoint:

`GET /api/v1/places`

The decision should consider:

- Coverage of Nigerian states, cities and relevant towns.
- Accuracy and consistency of place names.
- Availability of coordinates for selected places.
- Search quality and response time.
- Provider usage limits and licensing, where applicable.
- Whether the data can be maintained without depending on an unavailable external service.

No specific places provider or bundled dataset is recorded as approved in the supplied documentation.

### 9.4 Location Verification Checklist

| Test ID | Verification Activity                       | Expected Result                                                                            | Status     |
| ------- | ------------------------------------------- | ------------------------------------------------------------------------------------------ | ---------- |
| LOC-01  | Confirm the selected Nigerian places source | A documented source decision is available                                                  | UNVERIFIED |
| LOC-02  | Examine Nigerian place coverage             | Selected source contains the required Nigerian locations                                   | UNVERIFIED |
| LOC-03  | Test manual place search                    | Users can search for and select a Nigerian place                                           | UNVERIFIED |
| LOC-04  | Verify the places endpoint                  | `GET /api/v1/places` returns the documented place search response                          | UNVERIFIED |
| LOC-05  | Verify selected place coordinates           | A selected place provides valid coordinates                                                | UNVERIFIED |
| LOC-06  | Test location input validation              | Invalid coordinates are rejected by the backend                                            | UNVERIFIED |
| LOC-07  | Verify coordinate rounding                  | Server rounds coordinates to the required location cell                                    | UNVERIFIED |
| LOC-08  | Verify timezone handling                    | The supplied device timezone is handled correctly                                          | UNVERIFIED |
| LOC-09  | Test approximate device location            | The app can request and submit a one-shot approximate location                             | UNVERIFIED |
| LOC-10  | Test manual selection fallback              | Users can select a place when device location is unavailable                               | UNVERIFIED |
| LOC-11  | Test geocoder failure handling              | If an external geocoder is selected and unavailable, phone location remains an alternative | UNVERIFIED |

### 9.5 Approximate Location and Privacy

The Android architecture specifies the use of approximate location rather than precise or continuous location tracking.

The documented approach is:

- Request location permission only after the user chooses Use my location.
- Use a one-shot location request.
- Do not request background location permission.
- Round coordinates to two decimal places on the Android device before submission.
- Round coordinates again on the backend.
- Send the device timezone name with the location.
- Allow manual place selection when location permission is denied or the device location request fails.

The Android documentation records approximate location as accurate to about three square kilometres, which is considered sufficient for Climora's 0.1-degree location cells.

### 9.6 Findings

| Item                         | Finding                                                         |
| ---------------------------- | --------------------------------------------------------------- |
| Nigerian places source       | Not selected (OD-04)                                            |
| Bundled Nigerian places list | Documented option; not verified                                 |
| External geocoding provider  | Documented option; not selected                                 |
| Manual location endpoint     | Documented as `GET /api/v1/places`; implementation not verified |
| Location module              | Placeholder in supplied backend ZIP snapshot                    |
| Approximate device location  | Documented in Android architecture                              |
| Coordinate rounding          | Documented requirement; implementation not verified             |
| Timezone handling            | Documented requirement; implementation not verified             |
| Location fallback            | Manual selection and phone location behaviour documented        |

### 9.7 Evidence

Supporting evidence should include:

- The approved Nigerian places source decision.
- Dataset or provider details.
- Sample Nigerian place search results.
- API request and response test results.
- Coordinate validation and rounding test results.
- Timezone handling test results.
- Android approximate location permission and request results.
- Tests showing the manual selection fallback.

Evidence Reference: Pending verification.

---

## 10. Consolidated Verification Results

### 10.1 Overall Verification Summary

The verification activities are grouped into six areas covering the external services, backend dependencies and location data.

| Verification Area                 | Test IDs         | Number of Checks | Current Status |
| --------------------------------- | ---------------- | ---------------: | -------------- |
| Open-Meteo Weather API            | OM-01 to OM-10   |               10 | UNVERIFIED     |
| Firebase Cloud Messaging          | FCM-01 to FCM-10 |               10 | UNVERIFIED     |
| Push Registration                 | REG-01 to REG-07 |                7 | UNVERIFIED     |
| Android Push Notifications        | AND-01 to AND-11 |               11 | UNVERIFIED     |
| Laravel and Backend Dependencies  | DEP-01 to DEP-11 |               11 | UNVERIFIED     |
| Nigerian Places and Location Data | LOC-01 to LOC-11 |               11 | UNVERIFIED     |
| **Total**                         |                  |           **60** |                |

At the time of preparing this report, the verification checklist contains 60 checks. These checks have not yet been supported by recorded execution evidence.

### 10.2 Backend Snapshot Findings

The supplied `climora-main (2).zip` was inspected to establish the implementation baseline.

| Component                      | Finding from Supplied Snapshot                                                                        |
| ------------------------------ | ----------------------------------------------------------------------------------------------------- |
| Laravel framework              | Laravel 13 foundation is present                                                                      |
| Composer dependencies          | Backend dependency configuration is present                                                           |
| Open-Meteo integration         | No completed weather provider integration identified                                                  |
| Firebase server integration    | No Firebase server package declared in `composer.json`                                                |
| External service configuration | No completed Climora Open-Meteo or FCM configuration identified                                       |
| Weather module                 | Placeholder structure                                                                                 |
| Notifications module           | Placeholder structure                                                                                 |
| Location module                | Placeholder structure                                                                                 |
| Push registration endpoint     | Not present in the supplied `routes/api.php`                                                          |
| Existing API route             | Basic authenticated user route                                                                        |
| Automated tests                | Foundation tests are present; external integration tests are not established by the supplied snapshot |
| Android project                | Not included in the supplied backend ZIP                                                              |

These findings describe the supplied ZIP snapshot. They should not be treated as confirmation of the current live repository state without checking the latest shared branch.

### 10.3 Documented Requirements Versus Implementation

The project documentation contains approved integration decisions and expected behaviour for the external services.

However, documentation of a requirement does not demonstrate that its implementation works.

The current position is therefore:

- Open-Meteo has been selected as the weather provider, but live backend communication and response handling require testing.
- Firebase Cloud Messaging has been selected for push delivery, but backend authentication, message submission and Android reception require testing.
- The push registration lifecycle is documented, but the endpoint and its behaviour require implementation and verification.
- Laravel 13 and the required backend dependencies are documented, but the compatibility checks must be supported by actual environment and test results.
- Nigerian place search is required, but its data source remains an open decision under OD-04.

### 10.4 Outstanding Verification Work

The following activities remain necessary before the integrations can be considered verified:

1. Run the Open-Meteo API checks and record actual responses, failures and handling results.
2. Confirm Firebase project configuration and backend service account authentication.
3. Implement and test FCM HTTP v1 message submission.
4. Confirm the Firebase registration method with the Android developer and test the complete registration lifecycle.
5. Perform Android permission, foreground, background and real-device notification tests.
6. Confirm the Laravel, PHP, Composer and database versions in the development environment.
7. Complete the Firebase package compatibility investigation and decide whether direct HTTP communication is required.
8. Select the Nigerian places source and test its search results and location handling.
9. Attach relevant logs, screenshots, API responses and automated test results to the evidence register.

### 10.5 Verification Conclusion

The supplied documentation establishes the intended external integration architecture and the requirements against which the services will be tested.

The supplied backend snapshot provides the Laravel foundation but does not establish that the external integrations are complete or operational.

Consequently, the integrations remain unverified until the relevant tests have been executed, reviewed and supported by evidence.

---

## 11. Evidence Register

### 11.1 Purpose

This register identifies the evidence required to support the verification results in this report.

Evidence may include API responses, automated test output, configuration checks, application logs, screenshots and real-device test results.

No test should be marked PASS based only on documentation or an expected result. The test must be executed and its result recorded.

### 11.2 Evidence Tracking Table

| Evidence ID | Verification Area              | Required Evidence                                                         | Evidence Reference | Status  |
| ----------- | ------------------------------ | ------------------------------------------------------------------------- | ------------------ | ------- |
| EV-01       | Open-Meteo API                 | Successful forecast API response and field validation results             | Pending            | PENDING |
| EV-02       | Open-Meteo error handling      | Timeout, HTTP error and retry test results                                | Pending            | PENDING |
| EV-03       | Weather data storage           | Evidence of valid weather data being stored and duplicate handling tested | Pending            | PENDING |
| EV-04       | Firebase configuration         | Development, staging and production Firebase project configuration checks | Pending            | PENDING |
| EV-05       | Firebase authentication        | Backend service account authentication test results                       | Pending            | PENDING |
| EV-06       | FCM HTTP v1                    | Message submission response and provider error test results               | Pending            | PENDING |
| EV-07       | Push registration              | Registration API requests, responses and database verification            | Pending            | PENDING |
| EV-08       | Notification payload           | Sample data message and privacy inspection                                | Pending            | PENDING |
| EV-09       | Android notifications          | Foreground and background notification test results                       | Pending            | PENDING |
| EV-10       | Android permissions            | Notification permission and channel test results                          | Pending            | PENDING |
| EV-11       | Backend dependencies           | PHP, Composer, Laravel and dependency compatibility outputs               | Pending            | PENDING |
| EV-12       | Database compatibility         | MySQL connection, migration and test results                              | Pending            | PENDING |
| EV-13       | Firebase package investigation | Compatibility findings and selected implementation approach               | Pending            | PENDING |
| EV-14       | Nigerian places data           | Approved source decision and sample search results                        | Pending            | PENDING |
| EV-15       | Location handling              | Coordinate validation, rounding and timezone test results                 | Pending            | PENDING |

### 11.3 Evidence Storage

Verification evidence should be stored in the project repository or an agreed team-accessible location.

Evidence files should use clear names that identify the verification area and test.

Examples:

- `open-meteo-forecast-response.json`
- `open-meteo-error-handling-results.md`
- `fcm-authentication-test.md`
- `fcm-message-submission-response.json`
- `push-registration-api-tests.md`
- `android-notification-test-results.md`
- `backend-dependency-check.md`
- `nigerian-places-source-review.md`

Sensitive credentials, service account private keys, access tokens and personal user data must not be committed to the repository.

### 11.4 Evidence Review

Before a test result is updated:

1. Confirm that the test was actually executed.
2. Record the environment and relevant software versions.
3. Record the expected and actual results.
4. Attach or reference the supporting evidence.
5. Identify any failure, limitation or outstanding issue.
6. Have the relevant team member review the result.

The report should be updated as the team completes its assigned verification activities.

### 11.5 Evidence Status

| Status    | Meaning                                                          |
| --------- | ---------------------------------------------------------------- |
| PENDING   | Evidence has not yet been supplied                               |
| AVAILABLE | Supporting evidence has been collected but still requires review |
| REVIEWED  | Evidence has been examined and accepted                          |
| REJECTED  | Evidence is insufficient or does not support the reported result |

Evidence status and test status are separate. A test should only be marked PASS when its execution result supports the expected behaviour.

---

## 12. Conclusion

This report establishes the verification plan and current assessment of Climora's external API integrations and supporting backend dependencies.

The review covered the Open-Meteo Weather API, Firebase Cloud Messaging, push registration, Android notification requirements, Laravel 13 dependency compatibility and Nigerian location data.

The supplied backend snapshot confirms that the Laravel foundation and supporting project structure are available. However, it does not establish that the external integrations have been fully implemented or tested.

Several integration requirements have been documented, while important decisions and implementation activities remain outstanding. These include Firebase package compatibility, the Nigerian places data source, push registration implementation and live API verification.

The verification results will be updated as the team completes its assigned activities and provides supporting evidence.

At this stage, no external integration is declared fully verified based solely on the documentation review.

---

## 13. Revision History

| Version | Date             | Description                                                                                                  | Author |
| ------- | ---------------- | ------------------------------------------------------------------------------------------------------------ | ------ |
| 1.0     | 26 December 2026 | Initial verification report structure, documentation review and verification checklist prepared for Issue #4 | Reborn |

---
