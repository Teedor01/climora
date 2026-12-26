# System overview

## Purpose

Climora is an Android app and a backend that turn weather and air-quality data into a dashboard, a daily briefing and background alerts. The backend refreshes data, generates recommendations with a trained model ([ADR-14](architecture-decisions.md#adr-14-trained-machine-learning-model-for-recommendations)), evaluates current and forecast conditions for alerts and sends push notifications. The app displays results, asks for permissions and shows notifications. See [Product overview](../01-product/product-overview.md).

## Architecture in one paragraph

A native Android app talks over HTTPS to one Laravel API, which is a modular monolith deployed as a single application with a scheduler and a queue worker, backed by one MySQL database. Weather is fetched by background jobs for each rounded location cell, never when a user opens the app. Alerts are evaluated in the background against shared snapshots and pass through a state machine (cooldown, hysteresis, quiet hours) before anything is pushed through Firebase Cloud Messaging. Recommendations are predictions of a trained model, presented with templates; a language model is optional. Alerts give preventive and responsive guidance from reviewed templates. The notification inbox in the database is the complete record, so a push that is delayed or lost never removes history.

See [Diagram 01](../diagrams/01-system-context.md) and [Diagram 02](../diagrams/02-logical-layers.md).

## Status tags

Technical statements carry one of the tags defined in the [root README](../README.md#status-tags): CONFIRMED, DECISION, ASSUMPTION, FUTURE, UNVERIFIED.

## Architectural principles

| # | Principle | Consequence |
|---|---|---|
| P1 | Simplest architecture that satisfies the requirements | One backend deployable, one database, no extra services in the MVP |
| P2 | Shared work is done once | One weather fetch per location cell, evaluated for all users in that cell |
| P3 | Detect, create, decide, send and record are separate steps | Each is independently testable and retryable |
| P4 | A trained model generates recommendations; thresholds drive alerts | Safeguards are documented separately from the model. A language model never decides risk or overrides predictions |
| P5 | Providers sit behind adapters | Open-Meteo and FCM can be replaced without touching business rules |
| P6 | The app holds presentation logic only | Predictions, alert thresholds and eligibility decisions live on the backend, so they can change without a new APK |
| P7 | Graceful degradation | Last-known data with its age, a stale state, and the inbox when push fails |
| P8 | Privacy by default | Coarse stored location, explicit permissions, deletion path |
| P9 | The client is untrusted | The backend authenticates, validates and authorises every request. No secret is shipped in the APK |
| P10 | No abstraction without a purpose | Each class or layer must own a defined responsibility |

## Key design decisions

| # | Decision | Reason | Status |
|---|---|---|---|
| D1 | Weather is fetched per location cell by a scheduled job, never inside an API request | Keeps provider usage independent of traffic | DECISION. Cell size 0.1 degree is an ASSUMPTION |
| D2 | API requests read only from the database | Responses stay fast and work when the provider is down | DECISION |
| D3 | Alert processing has five steps: detect, create, decide, send, record | Each step fails and retries differently | DECISION |
| D4 | Notification history is stored independently of push delivery | Push is best-effort | DECISION |
| D5 | Push messages are data messages that the app turns into notifications | The app controls channel, text and tap action, and one code path handles foreground and background | DECISION. Request format verified in the Firebase spike |
| D6 | Database cache and queue drivers in the MVP | One datastore, no extra infrastructure | ASSUMPTION |
| D7 | Business logic sits in services shared by every client of the API | One rule set | DECISION |
| D8 | One access token and at most one push registration per app installation | Signing out cleanly removes both | DECISION |
| D9 | The app caches the last successful responses in app-private storage | Offline viewing of last-known data. Cleared with the token | DECISION |
| D10 | Recommendations come from a trained multi-label model (ADR-14) | Several recommendations can apply to one scenario | DECISION. Serving is open (OD-29) |
| D11 | Smart Alerts are proactive and actionable, separate from the model (ADR-15) | Users need time to prepare | DECISION |
| D12 | Model outputs never leave the backend (ADR-16) | They are not user information | DECISION |

## Glossary

| Term | Meaning |
|---|---|
| ADR | Architecture Decision Record |
| Alert episode | One continuous period during which a rule's condition is met, from opening to clearing |
| Apparent temperature | Feels-like temperature combining air temperature, humidity and wind |
| AQI | Air Quality Index |
| APK | Android application package, the installable file |
| CAMS | Copernicus Atmosphere Monitoring Service, the model behind Open-Meteo's global air-quality data |
| Cell | A location rounded to 0.1 degree. Weather is fetched once per cell and shared |
| Cooldown | Minimum time before the same rule may notify again |
| Data message | An FCM message with custom key-value data that the app handles itself |
| Dedupe key | A unique value per alert episode that blocks duplicate notifications |
| Derived condition | A named band computed from raw measurements, for example heat band high |
| Eloquent | Laravel's database layer |
| Expired | Weather data older than 6 hours, no longer shown |
| FCM | Firebase Cloud Messaging |
| Form Request | A Laravel class that validates one kind of incoming request |
| GAID | General Application and Implementation Directive 2025 under the Nigeria Data Protection Act |
| Heartbeat | A timestamp written regularly to prove a process is running |
| Hysteresis | A gap between the trigger value and the clear value that prevents flapping |
| Idempotent | Safe to run more than once with the same result |
| Inbox | The stored list of notifications, independent of push delivery |
| Install | One installation of the app on one phone. It has one access token |
| Keystore | The Android Keystore system that holds cryptographic keys |
| Label | One kind of recommendation the model can predict |
| LLM | Large language model. Optional presentation layer only |
| Model version | Identifier of the trained model that produced a briefing |
| Modular monolith | One deployable application split into modules with dependency rules |
| NDPA, NDPC | Nigeria Data Protection Act 2023, and the Nigeria Data Protection Commission |
| Policy | A Laravel class that decides whether a user may act on a record |
| Push registration | The FCM identifier of an installation, stored so the backend can send to it |
| Queue worker | A process that runs queued jobs |
| Sanctum | Laravel's package for API token authentication |
| Scheduler | Laravel's mechanism that decides which tasks are due each minute |
| Snapshot | A stored, validated weather or air-quality reading for one cell |
| Stale | Weather data older than 90 minutes but not yet expired |
| Supervisor | A tool that keeps worker processes running |
| UV index | Standard scale of ultraviolet radiation strength |
