# Backend architecture

The backend is a Laravel 13 application that exposes a JSON API, runs a scheduler and queue workers, and uses MySQL. Controllers stay thin, services hold the business logic, models describe data, and adapters hide the outside world. Diagrams: [backend components](../diagrams/04-backend-components.md), [briefing generation](../diagrams/07-briefing-generation-flow.md), [alert processing](../diagrams/08-alert-processing-sequence.md).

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
                     Inference (feature preparation, model interface), Jobs, Http
    Alerts/          Models (AlertRule, AlertState), Services (AlertEvaluator,
                     AlertStateMachine, AlertComposer), Listeners, Jobs, Http, Policies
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
| Health (`HealthController`, checks in `Support/HealthCheck`) | `routes/web.php` | none, returns status only |

Custom middleware: the app version gate (reads `X-App-Version`, returns `426` below the minimum supported version), a request identifier for log correlation, and the throttle limiters from the [API specification](../03-technical-specs/api-specification.md#5-rate-limits).

## 4. Validation, authorisation and data access

Every write endpoint has a Form Request. Every user-owned model has a policy: Location, AlertRule, PushRegistration, Notification and UserPreference. The main protection is structural: controllers load records only through the signed-in user's relationships. Policies are the second layer. Eloquent and migrations are the only data access. Multi-step state changes such as alert transitions run in a database transaction. Loops over users in a cell use chunked queries and eager loading. No repository layer is created, because Eloquent already provides the needed abstraction.

## 5. External integrations

`WeatherProvider`, `AirQualityProvider`, `PushSender` and `RecommendationModel` are the only interfaces created for replacement. `RecommendationModel` takes a feature vector and returns per-label scores, so the serving choice (OD-29) stays behind it. Each adapter makes exactly one attempt per call, validates the response and returns a plain object. Retries belong to the queued job. See [Integrations](integrations.md).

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
| `ModelUnavailable` | RecommendationModel | OD-30 behaviour. Error logged, job retries |

Logging uses daily files with an `integrations` channel for provider and FCM calls and a `security` channel for sign-in failures, password changes, deletion requests and registration changes. Entries carry a request or job identifier. Tokens, passwords, push registration identifiers and precise coordinates are never logged. Retention is 14 days (ASSUMPTION).

## 9. Configuration

Environment files differ per environment, `.env.example` is kept current, `env()` is read only inside `config/` files, and tunables (cell size, refresh intervals, thresholds, retention, minimum app version) live in `config/climora.php`. See [Environment configuration](../04-operations/environment-configuration.md).

## 10. What is deliberately not built

No repository layer, command bus, per-service interface, DTO for every array, or microservice. Each would add files without adding a capability the requirements need.

---

## Recommendation engine (Daily Briefing)

Recommendations are generated primarily by a trained multi-label model ([ADR-14](architecture-decisions.md#adr-14-trained-machine-learning-model-for-recommendations), [Recommendation model](recommendation-model.md)). No model exists yet, and the serving method is open (OD-29).

### Inputs and schedule

| Item | Decision |
|---|---|
| Weather inputs | Current values and the 48 hour forecast from the user's cell snapshot, restricted to the user's local day |
| User inputs | Units, air-quality switch and the location timezone |
| Air quality | Shown as a notice without advice, only when enabled and not expired. Not a model input unless OD-35 decides so |
| Scheduled generation | A task every 30 minutes finds verified users whose local time is past 05:30 and who have no briefing, or only a failed one, for their local date, then queues one `GenerateBriefing` job per user in chunks (ASSUMPTION) |
| On-demand generation | If the app requests today's briefing and it is missing while a usable snapshot exists, the builder runs inside the request. No weather provider call is made. Whether inference can run inside the request depends on model serving (OD-29) |
| Regeneration | On `UserLocationChanged`. Otherwise once per local day. Intraday updates are FUTURE |

### Derived conditions

Bands describe conditions for display and summaries. **They do not select recommendations.** Band edges are held in `config/climora.php` and are ASSUMPTIONS for review against authoritative sources (OD-10). They are not medical guidance.

| Condition | Computed from | Bands |
|---|---|---|
| Heat | Highest apparent temperature in the local day | Mild below 30, warm 30 to 34.9, hot 35 to 39.9, extreme 40 and above (degrees Celsius) |
| Cool | Lowest temperature in the local day | Cool below 20 degrees Celsius |
| UV | Highest UV index in daylight hours | Low 0 to 2, moderate 3 to 5, high 6 to 7, very high 8 to 10, extreme 11 and above |
| Rain risk | Highest hourly precipitation probability, and total precipitation | Low below 30 percent, moderate 30 to 59, high 60 and above. Heavy rain at a 20 mm total |
| Wind | Highest gust | Calm below 30 km/h, breezy 30 to 49, strong 50 to 69, very strong 70 and above |
| Air quality (informational) | Current AQI value | US AQI categories (display scale is OD-09) |

### Prediction and selection

`BriefingBuilder` prepares features from the snapshot, requests label scores through the `RecommendationModel` interface, selects labels using per-label score thresholds, and renders approved templates. Display order comes from each label's defined priority. Summary and data-limitation notices are added by the application, not predicted.

### Missing and invalid data

| Situation | Behaviour |
|---|---|
| No snapshot, or snapshot expired | No briefing is produced. The API returns `503 weather_unavailable` for today; a failed generation is recorded |
| Snapshot stale | A briefing is generated and a limitation notice states the data age |
| Optional field null (missing, or nulled by validation) | Never invented. Handling is OD-30. Status is `partial` and a limitation notice is added |
| Model unavailable, prediction error or incomplete output | No recommendations are produced. A `failed` record is stored and the API returns `503 briefing_unavailable` |
| No label selected | A notice says no specific recommendation was produced and that this does not mean conditions are safe |
| Uncertain prediction | Handling is OD-28 |

No measurement shown to users is estimated, interpolated or invented.

### Storage

One `daily_briefings` row per user per local date. `content` holds ordered user-facing items with type, label, category, priority, parameters and rendered text. `model_scores` and `model_version` are internal and never serialised to clients. `weather_snapshot_id` records the source snapshot. Text comes from English templates with the user's units applied at generation time. Briefings are kept 30 days.

### Optional language layer (FUTURE)

Not required for the MVP. It may rephrase or explain model predictions under the limits in [Recommendation model](recommendation-model.md#11-optional-language-layer). Template text is always generated and is the fallback.

### Role of AI/ML

The AI/ML Engineer owns features, training, evaluation and model versioning. Responsibilities and deliverables are in [Data analysis and ML responsibilities](../06-delivery/data-and-ml-responsibilities.md).

---

## Alert engine (Smart Alerts)

Alerts are proactive, time-aware and actionable: see [Smart Alerts](smart-alerts.md) and [ADR-15](architecture-decisions.md#adr-15-proactive-and-actionable-smart-alerts). They are separate from the recommendation model. Each fresh snapshot for a cell triggers one evaluation of current and forecast values, checked against each user's rules.

### Five separate steps

| Step | Question answered | Done by | Output |
|---|---|---|---|
| 1. Detect a condition | What is each alert metric now and in the forecast for the rest of the local day? | `ConditionDeriver`, once per cell | Metric values and timings shared by users in the cell |
| 2. Create an alert | Does a current or forecast value meet a rule, and is it new or materially changed? | `AlertStateMachine` decides; `AlertComposer` writes the guidance | A state change and an inbox notification |
| 3. Decide whether to notify | May this user be pushed to now? | `NotificationPolicy` (see [Notification system](../03-technical-specs/notification-system.md#7-eligibility-policy)) | Push, hold or no push, with a reason |
| 4. Send | Deliver one message to one installation | `SendPushNotification` job | An FCM request |
| 5. Record | What happened to each attempt? | `NotificationService` | A `notification_deliveries` row per registration |

### Default rules and user bounds

Each user receives these rules at registration, copied from `config/climora.php`. Values are ASSUMPTIONS for review by the Data Analyst and Business Analyst roles. Every condition also has an `info` rule for preventive advice, and `humidity` has no agreed values yet (OD-36).

| Condition | Metric | Warning at | Critical at | Clears at or below | Adjustable range |
|---|---|---|---|---|---|
| `heat` | Highest apparent temperature, degrees Celsius | 35 | 40 | Threshold minus 2 | Warning 30 to 40, critical 36 to 46 |
| `uv` | Highest UV index | 8 | 11 | Threshold minus 1 | Warning 6 to 10, critical 9 to 13 |
| `rain` (warning and critical) | Total precipitation over 4 hours, millimetres | 10 | 30 | Half the threshold | Warning 5 to 30, critical 15 to 80 |
| `strong_wind` | Highest gust, kilometres per hour | 50 | 70 | Threshold minus 10 | Warning 35 to 70, critical 55 to 100 |

Current implementation note (1 January 2027): registration creates the eight warning/critical rows above. A non-destructive existing-user backfill migration has been added but still needs to be run by the developer. Their documented values remain assumptions for Data Analyst and Business Analyst review. The preventive `info` rules and humidity thresholds are not populated until OD-36 is resolved.

Users can enable or disable a rule, move its threshold within the range and change its cooldown (default 180 minutes, allowed 60 to 720). A critical threshold must stay above its warning threshold. Air quality has no alert rule in the MVP. Preventive rain advice uses forecast precipitation probability and totals.

### State machine

Each user and rule has one `alert_states` row with status `clear`, `upcoming` or `active`.

| Current state | Event | Next state | Side effects |
|---|---|---|---|
| clear | Forecast meets the rule later today | upcoming | `prepare` notification |
| clear or upcoming | Value meets the rule now or imminently | active | `act` notification unless cooldown is running |
| upcoming | Material change in the forecast | upcoming | Superseding notification |
| upcoming | No longer forecast | clear | Earlier item marked superseded |
| active | Value stays above the clear value | active | Update only; supersede on material change |
| active | Value falls to the clear value or below | clear | Episode ends. No all-clear message |
| any | Rule disabled, location changed or account deleted | clear | Silent reset |
| any | No evaluation for 12 hours | clear | Silent reset by `ExpireStaleAlerts` |

Between the threshold and the clear value the state stays active. That gap is the hysteresis.

Cooldown applies within one phase, so a `prepare` message does not block the later `act` message. Whether a superseding message may bypass cooldown is part of OD-36.

Severity handling for one condition:

1. Rules are evaluated from highest severity down. If the critical rule opens an episode, a warning episode opened in the same evaluation gets no notification.
2. A critical episode is never held back by the warning rule's cooldown, because each rule has its own cooldown.
3. A warning episode that opens while a critical episode for the same condition is active gets no notification.
4. An `info` message is not sent while a warning or critical episode for the same condition is active.

### Deduplication and idempotency

| Mechanism | Prevents |
|---|---|
| `dedupe_key` of rule id, local date, phase and revision (or episode start), unique per user | Two inbox items for the same message, including after a retried job |
| One evaluation job per cell and snapshot with a unique job identifier | The same snapshot being evaluated twice at once |
| Row lock on the alert state inside a transaction that also writes the notification | Two workers racing on the same state |
| Cooldown | A new episode of the same rule notifying again too soon |
| Hysteresis | Flapping around a threshold |
| Dispatch after commit | A push job running before its notification row exists |

### Efficiency

Weather is fetched once per cell. The cell's metrics are computed once per snapshot. Users in the cell are loaded in chunks with their rules and states in a few queries. The database is written only when a state changes. One job per cell is enough at expected scale. Splitting a large cell into chunk jobs is a later change that alters no contract.

### Content and disclaimer

Alert text comes from reviewed templates chosen by condition, phase and time of day, in the user's units, with actionable guidance. Alerts are informational. The app states that Climora does not replace official warnings from the national meteorological agency.
