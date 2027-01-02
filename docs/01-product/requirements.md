# Requirements

Priority is MVP or Later. Requirement IDs are stable and are used by the [traceability matrix](#3-traceability-matrix) and by [Testing strategy](../05-quality/testing-strategy.md).

## 1. Functional requirements

### Home Dashboard

| ID | Requirement | Priority |
|---|---|---|
| HD-01 | Show current conditions for the active location: temperature, feels-like, precipitation, wind, humidity, and UV where the provider supplies them | MVP |
| HD-02 | Show the active location name and allow the user to change it | MVP |
| HD-03 | Show a weather summary for the local day | MVP |
| HD-04 | Show derived indicators (for example heat band, UV band) and air quality when enabled | MVP |
| HD-05 | Link to today's briefing | MVP |
| HD-06 | List upcoming and active alerts | MVP |
| HD-07 | Show data freshness and a stale state | MVP |
| HD-08 | Provide loading, empty and error states | MVP |

### Daily Briefing

| ID | Requirement | Priority |
|---|---|---|
| DB-01 | Generate a daily summary per user per local day | MVP |
| DB-02 | Give clothing, hydration, outdoor activity, suggested activity times and precaution recommendations, generated primarily by a trained ML model (activity times: OD-32) | MVP |
| DB-03 | Give each recommendation a priority level | MVP |
| DB-04 | Handle missing or invalid inputs and model failure by stating a limitation, never by inventing values | MVP |
| DB-05 | Optionally rephrase or explain model predictions with a language model that never decides or overrides them | Later |
| DB-06 | Never present a missing recommendation as meaning conditions are safe | MVP |
| DB-07 | Distinguish a briefing that does not exist from one that could not be generated | MVP |

### Smart Alerts

| ID | Requirement | Priority |
|---|---|---|
| SA-01 | Condition-based alerts with severity classification | MVP |
| SA-02 | User-adjustable thresholds within safe bounds | MVP |
| SA-03 | Notification preferences and quiet hours | MVP |
| SA-04 | Cooldown periods and duplicate prevention | MVP |
| SA-05 | Generate alerts while the app is not in use | MVP |
| SA-06 | Store notification history and delivery status independently of push delivery | MVP |
| SA-07 | User-controlled notification permission and push registration | MVP |
| SA-08 | Use current and forecast conditions to warn ahead of time, before conditions become dangerous | MVP |
| SA-09 | Give actionable guidance specific to the condition and appropriate to the delivery time | MVP |
| SA-10 | Avoid repetition; supersede advice when conditions change materially | MVP |
| SA-11 | Word forecasts as uncertain and use no unsupported measurement or advice | MVP |

### My Environment

| ID | Requirement | Priority |
|---|---|---|
| ME-01 | Show outdoor environmental information for the user's location from an external provider | MVP |
| ME-02 | Show air quality, if enabled, separately from weather and labelled as a modelled estimate | MVP (optional) |

### Settings

| ID | Requirement | Priority |
|---|---|---|
| ST-01 | Profile and account management, including password change and account deletion | MVP |
| ST-02 | Location preferences | MVP |
| ST-03 | Notification preferences and quiet hours | MVP |
| ST-04 | Units and display preferences | MVP |
| ST-05 | Privacy controls: consent withdrawal, data export, deletion | MVP |
| ST-06 | Permission management: show notification and location permission state and how to change it | MVP |

### Android app and account

| ID | Requirement | Priority |
|---|---|---|
| AP-01 | The client is a native Android app distributed as a signed APK | MVP |
| AP-02 | After a successful session, show last-known data with its age when the network is unavailable | MVP |
| AP-03 | Receive alert notifications through Firebase Cloud Messaging, with the inbox as the complete record | MVP |
| AP-04 | Detect an unsupported app version and direct the user to update | MVP (ASSUMPTION: needed because APKs are not updated automatically) |
| AU-01 | Registration, email verification, sign-in, sign-out and password reset using token-based authentication | MVP |

Note: AU-01 needs outbound email. The provider is an [implementation decision](../02-architecture/architecture-decisions.md#implementation-decisions).

## 2. Non-functional requirements

Numeric targets are ASSUMPTIONS to be validated by tests. None is a guarantee.

| ID | Area | Requirement |
|---|---|---|
| NFR-01 | Security | Every user-owned resource is protected by an authorization policy. Secrets live only in server environment variables. No secrets in the APK |
| NFR-02 | Privacy | Design aligns with the Nigeria Data Protection Act 2023 and the 2025 Directive: explicit consent for location and notifications, minimisation, defined retention, access and deletion |
| NFR-03 | Reliability | The app degrades to last-known data. No uptime figure is promised on a single server |
| NFR-04 | Performance | Initial design target: API response under 1 second at pilot scale for data served from stored snapshots |
| NFR-05 | Provider budget | External provider calls stay well inside provider limits |
| NFR-06 | Testability | Feature preparation, selection logic and the alert state machine are testable without network or database access. The model is evaluated on a held-out test set |
| NFR-07 | Observability | Failed jobs, provider errors and push failures are logged and visible |
| NFR-08 | Compatibility | Supported Android versions and device classes are an implementation decision (minimum SDK, OEM behaviour, devices without Google Play services) |
| NFR-09 | Accessibility | The app works with the platform screen reader, provides content descriptions and uses touch targets of at least 48 dp (ASSUMPTION based on platform guidance) |
| NFR-10 | Localisation | English only is assumed. Metric units by default and `Africa/Lagos` as the default timezone, both user-changeable |
| NFR-11 | Cost | Free tiers plus one small server. The budget is not yet known |
| NFR-12 | Battery and data use | No continuous location tracking and no background polling in the MVP |
| NFR-13 | Confidentiality of model outputs | Scores, probabilities, confidence and evaluation outputs never reach the app or a user-accessible endpoint |

## 3. Traceability matrix

Components are defined in [System architecture](../02-architecture/system-architecture.md#component-catalogue). Test cases (TC) are in [Testing strategy](../05-quality/testing-strategy.md#6-critical-test-cases). Roles are in [Development workflow](../06-delivery/development-workflow.md#component-ownership).

| Requirement | Module | Android components | Backend components | Tables | API | Jobs | Tests | Responsible roles |
|---|---|---|---|---|---|---|---|---|
| HD-01 to HD-04 | Home Dashboard | Home screen, view model, repository | WeatherService, ConditionDeriver, DashboardService | `weather_snapshots`, `air_quality_snapshots`, `user_locations`, `user_preferences` | `GET /dashboard`, `GET /weather` | RefreshCellWeather | TC-01 to TC-05, TC-28 | Android Developer, Backend Developer |
| HD-05 | Home Dashboard | Home screen | BriefingBuilder (read) | `daily_briefings` | `GET /dashboard` | none | TC-05 to TC-08 | Android Developer, Backend Developer |
| HD-06 | Home Dashboard | Alert list item | AlertEvaluator, AlertStateMachine (read) | `alert_states`, `alert_rules` | `GET /dashboard`, `GET /alerts` | EvaluateCellAlerts | TC-09 to TC-15 | Android Developer, Backend Developer |
| HD-07, HD-08 | Home Dashboard | Freshness badge, empty, error and loading states | WeatherService freshness | `weather_snapshots` | All weather endpoints, `503 weather_unavailable` | RefreshCellWeather | TC-02, TC-28, TC-29, TC-32 | Android Developer, Backend Developer |
| DB-01 to DB-03 | Daily Briefing | Briefing screen | BriefingBuilder, RecommendationModel | `daily_briefings` | `GET /briefings/{date}` | GenerateBriefing | TC-05 to TC-07, TC-39 | Android Developer, Backend Developer, AI/ML Engineer, Data Analyst |
| DB-04 | Daily Briefing | Partial and empty states | BriefingBuilder partial-input handling | `daily_briefings.status` | `GET /briefings/{date}` | GenerateBriefing | TC-06 to TC-08 | Backend Developer |
| DB-05 | Daily Briefing | none | FUTURE | `daily_briefings.content` | none | FUTURE | Number-consistency tests when adopted | Project Lead, AI/ML Engineer |
| DB-06, DB-07 | Daily Briefing | Unavailable and notice states | BriefingBuilder | `daily_briefings` | `GET /briefings/{date}` | GenerateBriefing | TC-39, TC-42, TC-43 | Android Developer, Backend Developer |
| SA-01, SA-02 | Smart Alerts | Rules screen | AlertEvaluator, rule bounds in configuration | `alert_rules` | `GET /alert-rules`, `PATCH /alert-rules/{id}` | none | TC-09, TC-10 | Android Developer, Backend Developer, Data Analyst (thresholds) |
| SA-03 | Smart Alerts, Settings | Notification settings | NotificationPolicy, PreferenceService | `user_preferences` | `GET`, `PATCH /preferences` | ReleaseHeldNotifications | TC-16 to TC-18 | Android Developer, Backend Developer |
| SA-04 | Smart Alerts | none | AlertStateMachine | `alert_states`, `notifications.dedupe_key` | none | EvaluateCellAlerts | TC-11 to TC-15 | Backend Developer |
| SA-05 | Smart Alerts | Messaging service | Scheduler tasks and queue jobs | all alert tables | none | all scheduled tasks and jobs | TC-11, TC-12, deployment checks | Backend Developer, DevOps Engineer |
| SA-06 | Smart Alerts | Inbox and history screens | NotificationService | `notifications`, `notification_deliveries` | `GET`, `PATCH`, `DELETE /notifications` | SendPushNotification | TC-19 to TC-22 | Android Developer, Backend Developer |
| SA-07, AP-03 | Smart Alerts, Settings | Permission flow, messaging service, channels | NotificationService, FcmSender | `push_registrations` | `PUT`, `DELETE /push-registration` | SendPushNotification | TC-20, TC-33, TC-34, TC-38 | Android Developer, Backend Developer |
| SA-08 to SA-11 | Smart Alerts | Alerts and inbox screens | AlertEvaluator, AlertStateMachine, AlertComposer | `alert_states`, `notifications` | `GET /alerts` | EvaluateCellAlerts, ReleaseHeldNotifications | TC-45 to TC-50 | Backend Developer, Data Analyst, Android Developer |
| ME-01, ME-02 | My Environment | My Environment screen, air-quality label | WeatherService, AirQualityProvider | `weather_snapshots`, `air_quality_snapshots`, `user_preferences` | `GET /environment` | RefreshCellWeather, RefreshCellAirQuality | TC-01 to TC-04, air-quality label and no-alert tests | Android Developer, Backend Developer |
| ST-01 | Settings | Profile screen | Identity, PreferenceService, PrivacyService | `users` | `GET`, `PATCH /me`, `POST /me/password`, `DELETE /me` | DeleteUserData | TC-24 to TC-27 | Android Developer, Backend Developer |
| ST-02 | Settings | Location screen, one-shot location request | LocationService | `user_locations` | `GET`, `PUT`, `DELETE /location`, `GET /places` | none | TC-30, TC-31, TC-36 | Android Developer, Backend Developer |
| ST-03, ST-04 | Settings | Preference forms | PreferenceService | `user_preferences` | `GET`, `PATCH /preferences` | none | TC-16 | Android Developer, Backend Developer |
| ST-05 | Settings | Privacy screen | PrivacyService | all user-owned tables | `GET /me/export`, `DELETE /me`, `DELETE /location` | DeleteUserData | TC-24 | Android Developer, Backend Developer |
| ST-06 | Settings | Permission status components | NotificationService | `push_registrations` | `PUT /push-registration` | none | TC-33, TC-36 | Android Developer |
| AP-01 | All | Signed release build | none | none | none | none | Release verification checklist | Android Developer, DevOps Engineer |
| AP-02 | All | Last-response cache | none | none | none | none | TC-32 | Android Developer |
| AP-04 | All | Version check at launch, update screen | App-version middleware, `GET /app-config` | none | `GET /app-config`, `426 app_update_required` | none | TC-35 | Android Developer, Backend Developer |
| AU-01 | Identity | Sign-in screens, token store | Identity | `users`, `personal_access_tokens`, `email_codes` | `/auth/*` | queued account mail | TC-25 to TC-27, TC-34, TC-37, TC-40 to TC-42 | Android Developer, Backend Developer |
| NFR-01 | All | Token store, network security configuration | Policies, scoped queries | all user-owned tables | every endpoint | none | TC-23 | all developer roles, QA Engineer verifies |
| NFR-02 | All | Consent screens, permission prompts | LocationService, PrivacyService | `users.consented_at`, `user_locations.consented_at` | `/location`, `/me` | prune command | TC-24, TC-30 | Business Analyst (notice), Backend Developer |
| NFR-03, NFR-07 | All | Stale and error states | Health checks | `failed_jobs` | `GET /health` | heartbeats, queue monitor | TC-28, deployment checks | System Architect, Backend Developer |
| NFR-05 | Weather | none | OpenMeteoClient, call counter | `weather_snapshots` | none | weather refresh dispatcher | daily cap test | Backend Developer |
| NFR-13 | All | none | Explicit response field lists, PrivacyService | `daily_briefings` | every endpoint | none | TC-44 | Backend Developer, QA Engineer |
