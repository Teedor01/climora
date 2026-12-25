# Backend architecture

The backend is a Laravel 13 application that exposes a JSON API, runs a scheduler and queue workers, and uses MySQL. Controllers stay thin, services hold every rule, models describe data, and adapters hide the outside world. Diagrams: [backend components](../diagrams/04-backend-components.md), [briefing generation](../diagrams/07-briefing-generation-flow.md), [alert processing](../diagrams/08-alert-processing-sequence.md).

Directory names follow the Laravel skeleton conventions and are **UNVERIFIED** for Laravel 13 until the project is generated.

## 1. Structure

```text
app/
  Modules/
    Identity/        Models, Http (controllers, requests), Policies
    Location/        Models, Services (LocationService, CellCalculator), Http, Policies
    Weather/         Models (WeatherSnapshot), Services (WeatherService, ConditionDeriver),
                     Providers (WeatherProvider, AirQualityProvider, OpenMeteoClient),
                     Data (plain value objects), Jobs, Events
    Briefing/        Models (DailyBriefing), Services (BriefingBuilder),
                     Rules (one class per recommendation rule), Jobs, Http
    Alerts/          Models (AlertRule, AlertState), Services (AlertEvaluator,
                     AlertStateMachine), Listeners, Jobs, Http, Policies
    Notifications/   Models (Notification, PushRegistration), Services (NotificationService,
                     NotificationPolicy), Push (PushSender interface, FcmSender),
                     Jobs, Http, Policies
    Environment/     Http, Services (EnvironmentViewService)
    Dashboard/       Http, Services (DashboardService)
    Settings/        Models (UserPreference), Services (PreferenceService, PrivacyService), Http
  Http/Middleware/   Shared middleware (app version gate, request id)
  Providers/         Application service providers
  Support/           Coordinates, time helpers, API response helper
bootstrap/app.php    Middleware, exception handling, routing registration
config/              climora.php (tunables), services.php (provider settings)
database/            migrations, factories, seeders
routes/              api.php, web.php (utility pages and health), console.php (schedule)
tests/               Unit, Feature, Integration
```

Modules are folders, not packages. Migrations stay in one directory so their order is simple.

## 2. Responsibility boundaries

| Part | Does | Must not |
|---|---|---|
| Route | Maps a URL to a controller and attaches middleware | Contain logic |
| Controller | Receives validated input, calls one service, returns JSON | Query across tables, apply rules, call providers |
| Form Request | Validates input and checks bounds | Touch the database beyond uniqueness checks |
| Policy | Answers whether this user may act on this record | Mutate data |
| Service | Implements one use case or rule set. Stateless, constructor-injected | Know about HTTP requests |
| Model | Relationships, casts, scopes | Hold business rules |
| Job | Runs a service in the background. Receives identifiers and loads fresh data | Contain logic of its own |
| Event and listener | Connect modules without a direct dependency | Carry large payloads |
| Adapter | Calls one external system, validates, returns plain objects | Use models or know about users |

## 3. Routing and middleware

| Route group | File | Middleware |
|---|---|---|
| Public authentication and `app-config` | `routes/api.php` | Throttle, app version gate |
| Authenticated API `/api/v1` | `routes/api.php` | `auth:sanctum`, `verified`, throttle, app version gate |
| Utility pages (email verification result, password reset form, privacy notice) | `routes/web.php` | Signed URLs and throttle. Needs a session only for the reset form (see OD-20) |
| Health | `routes/web.php` | none, returns status only |

Custom middleware: the app version gate (reads `X-App-Version`, returns `426` below the minimum supported version), a request identifier for log correlation, and the throttle limiters from the [API specification](../03-technical-specs/api-specification.md#5-rate-limits).

## 4. Validation, authorisation and data access

Every write endpoint has a Form Request. Every user-owned model has a policy: Location, AlertRule, PushRegistration, Notification and UserPreference. The main protection is structural: controllers load records only through the signed-in user's relationships. Policies are the second layer. Eloquent and migrations are the only data access. Multi-step state changes such as alert transitions run in a database transaction. Loops over users in a cell use chunked queries and eager loading. No repository layer is created, because Eloquent already provides the needed abstraction.

## 5. External integrations

`WeatherProvider`, `AirQualityProvider` and `PushSender` are the only interfaces created for replacement. Each adapter makes exactly one attempt per call, validates the response and returns a plain object. Retries belong to the queued job. See [Integrations](integrations.md).

## 6. Events

| Event | Raised by | Listened to by | Purpose |
|---|---|---|---|
| `WeatherSnapshotRefreshed` | Weather | Alerts | Weather knows nothing about users, so alert evaluation for that cell starts from a listener |
| `UserLocationChanged` | Location | Alerts, Briefing | Reset alert state and regenerate the briefing for the new cell |

All other collaboration uses direct service calls.

## 7. Notifications boundary

Laravel's built-in notification system is used only for account email (verification and password reset), queued on the `default` queue. Climora's own inbox, push registrations and delivery records are separate tables and services in the Notifications module. The default Laravel database notification channel is not used and its migration is not run, to avoid a clash with Climora's `notifications` table.

## 8. Exception handling and logging

Handling is configured centrally in `bootstrap/app.php`. API routes return the JSON error format in the [API specification](../03-technical-specs/api-specification.md#4-error-format). Domain exceptions have defined outcomes:

| Exception | Raised by | Outcome |
|---|---|---|
| `ProviderUnavailable` | Weather adapters | Job retries with backoff. The last snapshot stays in use |
| `InvalidProviderPayload` | Weather adapters | Snapshot not stored, warning logged, no retry of the same payload |
| `RegistrationInvalid` | FcmSender | Push registration deactivated, inbox item stays |
| `LocationInvalid` | LocationService | Request rejected with a validation error |

Logging uses daily files with an `integrations` channel for provider and FCM calls and a `security` channel for sign-in failures, password changes, deletion requests and registration changes. Entries carry a request or job identifier. Tokens, passwords, push registration identifiers and precise coordinates are never logged. Retention is 14 days (ASSUMPTION).

## 9. Configuration

Environment files differ per environment, `.env.example` is kept current, `env()` is read only inside `config/` files, and tunables (cell size, refresh intervals, thresholds, retention, minimum app version) live in `config/climora.php`. See [Environment configuration](../04-operations/environment-configuration.md).

## 10. What is deliberately not built

No repository layer, command bus, per-service interface, DTO for every array, or microservice. Each would add files without adding a capability the requirements need.

---

## Recommendation engine (Daily Briefing)

The briefing is produced by deterministic rules. No machine learning is involved and no language model touches a measurement or a safety decision.

### Inputs and schedule

| Item | Decision |
|---|---|
| Weather inputs | Current values and the 48 hour forecast from the user's cell snapshot, restricted to the user's local day |
| User inputs | Units, air-quality switch and the location timezone |
| Air quality | Informational input only, used only when the user enabled it and the data is not expired |
| Scheduled generation | A task every 30 minutes finds verified users whose local time is past 05:30 and who have no briefing for their local date, then queues one `GenerateBriefing` job per user in chunks (ASSUMPTION) |
| On-demand generation | If the app requests today's briefing and it is missing while a usable snapshot exists, the builder runs inside the request. This is computation on stored data with no external call |
| Regeneration | On `UserLocationChanged`. Otherwise once per local day. Intraday updates are FUTURE |

### Derived conditions

Band edges are held in `config/climora.php`. They are ASSUMPTIONS for the Data Analyst and AI/ML Engineer roles to review against authoritative sources before release. They are not medical guidance.

| Condition | Computed from | Bands |
|---|---|---|
| Heat | Highest apparent temperature in the local day | Mild below 30, warm 30 to 34.9, hot 35 to 39.9, extreme 40 and above (degrees Celsius) |
| Cool | Lowest temperature in the local day | Cool below 20 degrees Celsius |
| UV | Highest UV index in daylight hours | Low 0 to 2, moderate 3 to 5, high 6 to 7, very high 8 to 10, extreme 11 and above |
| Rain risk | Highest hourly precipitation probability, and total precipitation | Low below 30 percent, moderate 30 to 59, high 60 and above. Heavy rain at a 20 mm total |
| Wind | Highest gust | Calm below 30 km/h, breezy 30 to 49, strong 50 to 69, very strong 70 and above |
| Air quality (informational) | Current AQI value | US AQI categories (display scale is OD-09) |

### Rules

Priority 1 is high, 2 normal, 3 information.

| Rule | Category | Fires when | Priority |
|---|---|---|---|
| SUM-01 | Summary | Always, if a usable snapshot exists | 2 |
| CLO-01 | Clothing | Heat is warm or hotter. Suggest light, breathable clothing | 2 |
| CLO-02 | Clothing | Cool condition is true. Suggest a light jacket for cooler hours | 2 |
| CLO-03 | Clothing | Rain risk moderate or high. Suggest rain protection | 2 |
| HYD-01 | Hydration | Heat is warm. Suggest drinking water regularly | 3 |
| HYD-02 | Hydration | Heat is hot or extreme. Suggest extra water and shade breaks | 1 |
| ACT-01 | Outdoor activity | A window of at least 2 consecutive hours between 06:00 and 20:00 local time with apparent temperature below 32 degrees Celsius, rain probability below 40 percent, UV index 5 or below and gusts below 40 km/h. Suggest that window, or state that none is expected | 2 |
| ACT-02 | Outdoor activity | UV is very high or extreme, or heat is hot or extreme, between 11:00 and 16:00. Suggest avoiding strenuous activity in those hours | 1 |
| PRE-01 | Precaution | UV is high or above. Suggest sun protection. Priority 1 from very high | 2 or 1 |
| PRE-02 | Precaution | Heavy rain total reached. Suggest planning travel with care | 1 |
| PRE-03 | Precaution | Wind is strong or above. Suggest securing loose items and care outdoors | 2 |
| PRE-04 | Precaution | Air quality enabled and AQI category above moderate. Worded as an estimate with its grid size | 2 |
| LIM-01 | Notice | A rule was skipped for missing input, or the snapshot is stale. States what the briefing is based on | 3 |

Items are ordered by priority, then by category: Summary, Precaution, Outdoor activity, Hydration, Clothing, Notice. When two rules cover the same ground the higher-priority one wins (HYD-02 replaces HYD-01). The home screen preview shows the first three items.

### Missing and invalid data

| Situation | Behaviour |
|---|---|
| No snapshot, or snapshot expired | No briefing is generated. The app shows an empty state with the last update time |
| Snapshot stale | A briefing is generated and LIM-01 states the data age |
| Optional field null (missing, or nulled by validation) | Dependent rules are skipped. Status is `partial` and LIM-01 is added |
| Forecast missing | ACT-01 and ACT-02 are skipped |
| Air quality unavailable | PRE-04 is skipped without a notice |
| A rule raises an error | The error is logged, the rule is skipped, status is `partial` |

No value is ever estimated, interpolated or invented.

### Storage

One `daily_briefings` row per user per local date. `content` holds ordered items with rule id, category, priority, parameters and rendered text, so the app shows exactly what was generated. `weather_snapshot_id` records the source snapshot. Text comes from English templates with the user's units applied at generation time. Briefings are kept 30 days.

### Optional language layer (FUTURE)

A language model may later rephrase computed items. It is isolated from the decision logic: it receives only structured items (no names, email or coordinates), may not add, remove or reorder items, every number in its output must appear in the item's parameters or the output is discarded, template text is the fallback, it never touches alerts or measurements, and it runs as a separate queued job. Adopt only if template wording proves inadequate and a cost and privacy review passes.

### Role of AI/ML

The MVP contains no trained model. The AI/ML Engineer role owns the rule specification and the rule test dataset, and the optional language layer if it is adopted. A learned model, for example personalised thresholds, is considered only if usage data later shows a gap that rules cannot close.

---

## Alert engine (Smart Alerts)

Alerts are generated in the background whether or not the app is open. A new weather snapshot for a cell triggers one evaluation of that cell, and each user in the cell is checked against their own thresholds by in-memory comparison.

### Five separate steps

| Step | Question answered | Done by | Output |
|---|---|---|---|
| 1. Detect a condition | What is each alert metric for this cell right now? | `ConditionDeriver`, once per cell | Metric values shared by every user in the cell |
| 2. Create an alert | Does a metric cross this user's rule, and is it a new episode? | `AlertStateMachine`, per user and rule | A state change and, for a new episode, an inbox notification |
| 3. Decide whether to notify | May this user be pushed to now? | `NotificationPolicy` (see [Notification system](../03-technical-specs/notification-system.md#7-eligibility-policy)) | Push, hold or no push, with a reason |
| 4. Send | Deliver one message to one installation | `SendPushNotification` job | An FCM request |
| 5. Record | What happened to each attempt? | `NotificationService` | A `notification_deliveries` row per registration |

### Default rules and user bounds

Each user receives these rules at registration, copied from `config/climora.php`. Values are ASSUMPTIONS for review by the Data Analyst and Business Analyst roles. The metric covers the current hour and the next 3 hours (ASSUMPTION).

| Condition | Metric | Warning at | Critical at | Clears at or below | Adjustable range |
|---|---|---|---|---|---|
| `heat` | Highest apparent temperature, degrees Celsius | 35 | 40 | Threshold minus 2 | Warning 30 to 40, critical 36 to 46 |
| `uv` | Highest UV index | 8 | 11 | Threshold minus 1 | Warning 6 to 10, critical 9 to 13 |
| `heavy_rain` | Total precipitation over the window, millimetres | 10 | 30 | Half the threshold | Warning 5 to 30, critical 15 to 80 |
| `strong_wind` | Highest gust, kilometres per hour | 50 | 70 | Threshold minus 10 | Warning 35 to 70, critical 55 to 100 |

Users can enable or disable a rule, move its threshold within the range and change its cooldown (default 180 minutes, allowed 60 to 720). A critical threshold must stay above its warning threshold. Air quality has no alert rule in the MVP.

### State machine

Each user and rule has one `alert_states` row with status `clear` or `active`.

| Current state | Event | Next state | Side effects |
|---|---|---|---|
| clear | Metric reaches the threshold, no cooldown running | active | Set `episode_started_at`, create the inbox notification with its dedupe key, set `last_notified_at` and `cooldown_until` |
| clear | Metric reaches the threshold, cooldown still running | active | No notification. The episode is visible on the Alerts screen |
| active | Metric stays above the clear value | active | Update `last_value` and `last_evaluated_at` only |
| active | Metric falls to the clear value or below | clear | Clear `episode_started_at`. No notification |
| active | Rule disabled, location changed, or account deleted | clear | Silent reset |
| active | No evaluation for 12 hours | clear | Silent reset by `ExpireStaleAlerts` |

Between the threshold and the clear value the state stays active. That gap is the hysteresis.

Severity handling for one condition:

1. Rules are evaluated from highest severity down. If the critical rule opens an episode, a warning episode opened in the same evaluation gets no notification.
2. A critical episode is never held back by the warning rule's cooldown, because each rule has its own cooldown.
3. A warning episode that opens while a critical episode for the same condition is active gets no notification.

### Deduplication and idempotency

| Mechanism | Prevents |
|---|---|
| `dedupe_key` of rule id plus episode start, unique per user | Two inbox items for one episode, including after a retried job |
| One evaluation job per cell and snapshot with a unique job identifier | The same snapshot being evaluated twice at once |
| Row lock on the alert state inside a transaction that also writes the notification | Two workers racing on the same state |
| Cooldown | A new episode of the same rule notifying again too soon |
| Hysteresis | Flapping around a threshold |
| Dispatch after commit | A push job running before its notification row exists |

### Efficiency

Weather is fetched once per cell. The cell's metrics are computed once per snapshot. Users in the cell are loaded in chunks with their rules and states in a few queries. The database is written only when a state changes. One job per cell is enough at expected scale. Splitting a large cell into chunk jobs is a later change that alters no contract.

### Content and disclaimer

Alert text comes from templates with parameters, in the user's units. Alerts are informational. The app states that Climora does not replace official warnings from the national meteorological agency.
