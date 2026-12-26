# System architecture

## Tiers

| Tier | Responsibility | Lives in | Talks to |
|---|---|---|---|
| Client | Displays data, collects input, asks for permissions, registers for push, builds notifications, caches last responses | Android app | The API over HTTPS |
| Application | Routing, middleware, authentication, validation, authorisation, response shaping | Laravel API layer and console commands | Business logic |
| Business logic | Derived conditions, recommendation prediction, alert evaluation and state, notification eligibility | Module services in the Laravel app (model serving open, OD-29) | Models and integration adapters |
| Integration | Wraps each external system behind a small interface and returns plain data objects | Weather, air-quality and FCM adapters | Open-Meteo, FCM |
| Data | Accounts, locations, snapshots, briefings, alert state, notifications, push registrations, cache and queue tables | MySQL through Eloquent and migrations | The application tier only |
| Background processing | Runs scheduled tasks and queued jobs outside the request cycle | Scheduler (one cron entry) and Supervisor-managed queue workers, same codebase | Business logic and the data tier |

Diagrams: [system context](../diagrams/01-system-context.md), [logical layers](../diagrams/02-logical-layers.md), [Android app](../diagrams/03-android-app-architecture.md), [backend components](../diagrams/04-backend-components.md).

## Module boundaries

The five user-facing modules are built from these internal modules.

| Internal module | Owns | May depend on |
|---|---|---|
| Identity | Accounts, access tokens, email verification, password reset | none |
| Location | Saved location, cell calculation, timezone | Identity |
| Weather | Provider adapters, snapshots, freshness, derived conditions | Location |
| Briefing | Recommendation model inference, daily briefings | Weather, Location, Identity |
| Alerts | Alert rules, alert state, current and forecast evaluation, alert guidance | Weather, Location, Notifications |
| Notifications | Inbox, push registrations, delivery records, FCM sender | Identity |
| Environment | My Environment data | Weather, Location |
| Dashboard | Composes read-only views | Weather, Briefing, Alerts, Location |
| Settings | Preference and privacy operations | Writes only through the owning module |

Rules:

1. Dependencies follow the table. There are no cycles.
2. Dashboard and Settings hold no business rules.
3. Weather knows nothing about users.
4. Alerts never call FCM. They ask Notifications.
5. Adapters never use Eloquent models. They return plain data objects.
6. Models hold relationships, casts and scopes only.

## Component catalogue

Every component has one responsibility and a defined failure behaviour.

### Android app components

| ID | Component | Responsibility | Failure behaviour |
|---|---|---|---|
| A01 | Screens | Render the modules, navigation, and loading, empty, stale and error states from UI state | Show last-known data with a stale label, or an error state when no data exists |
| A02 | View models | Hold UI state, call repositories, trigger permission flows | Map errors to UI states. Never crash the screen |
| A03 | Repositories | Combine API client, cache and local settings behind one interface per resource | Fall back to cache when the network fails |
| A04 | API client | HTTPS calls with bearer token, timeouts, error mapping, app-version header | Map status codes to typed errors (see [Application architecture](application-architecture.md#api-communication)) |
| A05 | Token store | Keep the access token encrypted with a key held in the Android Keystore | If decryption fails, treat the user as signed out |
| A06 | Last-response cache | Store last successful responses in app-private storage | Cleared when the token is cleared |
| A07 | Messaging service | Receive FCM data messages and new registration events | Unknown message types are ignored. Errors are logged without data |
| A08 | Notification builder | Create notifications on the right channel and open the Alerts screen on tap | If notifications are blocked, nothing is shown and the inbox still has the item |
| A09 | Permission handling | Request notification and approximate location permissions after an explanation | Denied states show how to change the permission in system settings |
| A10 | Location request | One-shot approximate location request | Errors and timeouts offer manual place selection |

### Backend components

| ID | Component | Responsibility | Failure behaviour |
|---|---|---|---|
| B01 | Identity | Registration, sign-in, token issue and revoke, email verification, password reset | Throttled. Generic failure messages |
| B02 | LocationService | Validate coordinates, round to a cell, store the location and timezone | Invalid input is rejected |
| B03 | WeatherProvider adapter (OpenMeteoClient) | One call per cell, normalise to an internal object, enforce timeouts | Returns a typed error. WeatherService keeps the last snapshot |
| B04 | AirQualityProvider adapter | Separate call and model, labelled as a modelled estimate | Air quality is hidden. It never blocks weather |
| B05 | WeatherService | Refresh cells, store snapshots, serve the latest snapshot with its age | Serves stale data with its age |
| B06 | ConditionDeriver | Turn raw values into derived conditions. Pure function | Invalid inputs produce no condition |
| B07 | BriefingBuilder | Prepare features, obtain model predictions, render and store the briefing ([Recommendation model](recommendation-model.md)) | Model failure or missing inputs are reported, never filled with invented values |
| B08 | AlertEvaluator | Compare current and forecast values with each user's rules. Pure logic | Invalid inputs produce no alert |
| B09 | AlertStateMachine | Track upcoming and active episodes, changes, cooldown and hysteresis | Transitions are transactional and idempotent |
| B10 | NotificationPolicy | Decide push eligibility from preferences, quiet hours, severity and registrations | Defaults to inbox only when preferences are missing |
| B11 | NotificationService | Write inbox rows, dispatch delivery jobs, record results | The inbox row exists even when push fails |
| B12 | FcmSender | Send one message through FCM and classify the error | Invalid registration is deactivated. Transient errors retry |
| B13 | PreferenceService | Units, thresholds within bounds, quiet hours, notification switches | Out-of-range values are rejected |
| B14 | PrivacyService | Data export, account deletion, consent withdrawal | Deletion runs as an idempotent queued job |
| B15 | Scheduler tasks | Trigger refresh, briefing generation, release of held notifications, pruning, heartbeats | Tasks do not overlap |
| B16 | Queue jobs | Weather refresh, alert evaluation, push delivery, briefing generation, account mail, deletion | Retries with backoff. Failed jobs are stored |
| B17 | Health endpoint | Report database, scheduler, queue and weather freshness | Returns an error status for the uptime monitor |
| B18 | AppVersionGate | Reject unsupported app versions and serve `GET /app-config` | Unknown version header is treated as supported |
| B19 | RecommendationModel | Return per-label scores for a feature vector. Serving is open (OD-29) | Raises an error that BriefingBuilder handles (OD-30) |
| B20 | AlertComposer | Build time-appropriate guidance from reviewed templates | A missing template is an error, never an empty or invented message |

### Modules mapped to components

| Module | Android | Backend |
|---|---|---|
| Home Dashboard | A01 to A06 | B02, B05, B06, B07 (read), B08 and B09 (read) |
| Daily Briefing | A01 to A06 | B05, B06, B07, B19 |
| Smart Alerts | A01 to A04, A07 to A09 | B08 to B12, B15, B16, B20 |
| My Environment | A01 to A06 | B04, B05 |
| Settings | A01 to A05, A09, A10 | B01, B02, B11, B13, B14 |
