# Architecture decisions

The architecture recorded here is approved by the project team.

| Status | Meaning |
|---|---|
| Accepted | Approved and binding. Changes follow [change control](../DOCUMENT-CONTROL.md#change-control) |
| Deferred | An implementation selection outside the approved baseline, made during delivery |

## Decision index

| ADR | Title | Status |
|---|---|---|
| ADR-01 | Modular monolith instead of microservices | Accepted |
| ADR-02 | Laravel 13 as the backend | Accepted |
| ADR-03 | Native Android app instead of a web client | Accepted |
| ADR-04 | MySQL | Accepted |
| ADR-05 | Token-based authentication with Laravel Sanctum | Accepted |
| ADR-06 | Firebase Cloud Messaging for Android push | Accepted |
| ADR-07 | Laravel Scheduler and Queues with database drivers | Accepted |
| ADR-09 | Rule-based recommendations instead of machine learning | Accepted |
| ADR-10 | Open-Meteo as the weather provider | Accepted |
| ADR-11 | Single VPS hosting for the backend | Accepted |
| ADR-12 | Native Android client technology | Accepted |
| ADR-13 | APK distribution and update channel | Deferred |
| ADR-14 | PHP 8.4.1 minimum | Accepted |

## ADR-01 Modular monolith instead of microservices

| Field | Content |
|---|---|
| Status | Accepted |
| Context | A small team, one deployable server, one database, no independent scaling needs, and a requirement to avoid artificial service boundaries |
| Options | Modular monolith. Microservices. A monolith with no module boundaries |
| Decision | One Laravel application with logical modules and dependency rules ([System architecture](system-architecture.md#module-boundaries)) |
| Reasoning | One codebase, one deployment and one database is the simplest design that meets the requirements. Module rules keep the code maintainable |
| Consequences | A single point of failure at server level. Module boundaries are enforced by convention and review |
| Revisit when | A module needs a different runtime or scaling profile, or separate teams need independent releases |

## ADR-02 Laravel 13 as the backend

| Field | Content |
|---|---|
| Status | Accepted |
| Context | The backend needs routing, ORM, scheduler, queues, validation, policies and testing in one framework |
| Options | Laravel 13. Laravel 12. Django. Express |
| Decision | Laravel ^13.0 |
| Reasoning | Laravel 12 bug fixes ended on 13 August 2026 and its security fixes end on 24 February 2027, so starting on it would force a near-term upgrade. Other frameworks would add a new stack without benefit |
| Consequences | The team follows Laravel's release schedule. Some starter kits are no longer maintained, so authentication uses framework primitives (see ADR-05) |
| Revisit when | Laravel 14 is released, or support dates change |

## ADR-03 Native Android app instead of a web client

| Field | Content |
|---|---|
| Status | Accepted |
| Context | Climora is delivered as an Android APK. The product requires notification channels, runtime permissions and reliable push handling |
| Options | Native Android app. Cross-platform framework |
| Decision | An Android app is the only client. The backend is an API |
| Reasoning | The project direction is Android. Android provides first-class notification channels, runtime permissions and push handling |
| Consequences | Authentication is token based. Installed apps lag behind the server, so API compatibility and forced update handling are required. The framework choice is ADR-12 |
| Revisit when | Another platform is required |

## ADR-04 MySQL

| Field | Content |
|---|---|
| Status | Accepted |
| Context | Relational data with clear ownership and uniqueness rules |
| Options | MySQL. PostgreSQL. SQLite. MongoDB |
| Decision | MySQL with Eloquent and migrations |
| Reasoning | The data is relational and benefits from foreign keys, unique constraints and transactions. PostgreSQL would also work and was not chosen only because of the project decision |
| Consequences | JSON columns are used sparingly. Constraints carry correctness (dedupe keys, unique snapshots) |
| Revisit when | A feature needs capabilities MySQL lacks, or hosting offers only another engine |

## ADR-05 Token-based authentication with Laravel Sanctum

| Field | Content |
|---|---|
| Status | Accepted |
| Context | A mobile client cannot use browser cookie sessions. Sanctum documents API token issuing, revocation and abilities for mobile applications. Its tokens are hashed with SHA-256 and do not expire by default (verified in the Sanctum documentation) |
| Options | Sanctum personal access tokens. JWT. OAuth with a separate authorisation server. Cookie sessions |
| Decision | One Sanctum token per app installation, issued at sign-in, stored in the app encrypted with an Android Keystore key, revoked at sign-out. A token expiry is configured (OD-16) |
| Reasoning | It reuses the framework's mechanism, supports revocation per installation, and avoids a second identity system |
| Consequences | Authentication endpoints are written with Laravel primitives (hasher, password broker, email verification, throttling). The headless starter package is not used, since it targets session flows and its Laravel 13 compatibility is UNVERIFIED |
| Revisit when | Third-party API access, social sign-in or a second client type is required |

## ADR-06 Firebase Cloud Messaging for Android push

| Field | Content |
|---|---|
| Status | Accepted |
| Context | Alerts must reach users who are not in the app |
| Options | FCM. A self-hosted push mechanism. Email only |
| Decision | FCM through the HTTP v1 API from the backend and the Firebase SDK in the app. High-priority data messages that the app turns into notifications |
| Reasoning | FCM is the platform mechanism on Android and the project's preferred provider |
| Consequences | Dependency on Google Play services and a privacy disclosure. Push is best-effort. Devices without Google Play services get no push. Firebase's registration and server request formats are changing and must be confirmed in the spike |
| Revisit when | The spike shows the design cannot work, or a target audience lacks Google Play services |

## ADR-07 Laravel Scheduler and Queues with database drivers

| Field | Content |
|---|---|
| Status | Accepted |
| Context | Alerts and weather refresh must run when nobody uses the app |
| Options | Scheduler and Queues with the database driver. The same with Redis. Hosted cron plus a serverless queue |
| Decision | One cron entry, a Supervisor-managed worker pool, and the database driver for queue and cache in the MVP |
| Reasoning | No extra infrastructure and enough capacity at pilot scale. Moving to Redis is a configuration change when the triggers in [Operational requirements](../04-operations/operational-requirements.md#scaling-path) are met |
| Consequences | The database is a shared single point of failure. Cache lock support on the database driver must be confirmed (UNVERIFIED) |
| Revisit when | Queue or lock contention appears, or the backend moves to more than one server |

## ADR-09 Rule-based recommendations instead of machine learning

| Field | Content |
|---|---|
| Status | Accepted |
| Context | Recommendations and alerts are threshold decisions over a few weather values and affect safety |
| Options | Deterministic rules. A trained model. Rules with an optional language layer |
| Decision | Deterministic rules. A language layer for wording only is a future option, isolated from decisions |
| Reasoning | Rules are explainable and testable and need no training data, which does not exist |
| Consequences | Thresholds need expert review. Personalisation is limited to user-set thresholds |
| Revisit when | Usage data shows a recurring gap that rules cannot close |

## ADR-10 Open-Meteo as the weather provider

| Field | Content |
|---|---|
| Status | Accepted |
| Context | A provider with global coverage, a usable free tier and no key management |
| Options | Open-Meteo. OpenWeatherMap. WeatherAPI.com. Visual Crossing. Weatherstack. US National Weather Service (US only) |
| Decision | Open-Meteo for weather and optional air quality, behind adapter interfaces |
| Reasoning | Verified free allowance well above the planned usage, hourly and forecast data, no key, an air-quality endpoint. The adapter limits the cost of changing provider |
| Consequences | Non-commercial licence only, attribution required, no service level verified, air quality is coarse model data, accuracy for Nigeria unchecked |
| Revisit when | The project becomes commercial, accuracy checks fail, or outages exceed the threshold in [Integrations](integrations.md#fallback) |

## ADR-11 Single VPS hosting for the backend

| Field | Content |
|---|---|
| Status | Accepted |
| Context | The backend needs PHP, MySQL, cron, persistent workers, HTTPS and backups at low cost |
| Options | A self-managed VPS. A VPS with a management service. A managed Laravel platform. Vercel. Shared hosting. An institutional server |
| Decision | One Linux VPS running Nginx, PHP-FPM, MySQL, Supervisor and cron, with a smaller staging copy |
| Reasoning | The cheapest option that runs the actual architecture. Vercel's own guidance says queue workers and the in-process scheduler assume a container that stays active, so it does not suit this design |
| Consequences | The team administers the server, including updates, backups and monitoring. No automatic failover |
| Revisit when | Budget allows a managed platform, usage outgrows the server, or institutional hosting is offered |

## ADR-12 Native Android client technology

| Field | Content |
|---|---|
| Status | Accepted |
| Context | The client is Android-only and needs notification channels, runtime permissions, push handling, a one-shot location request and secure token storage |
| Options | Kotlin with Jetpack Compose. Kotlin with XML views. Flutter. React Native |
| Decision | Kotlin with Jetpack Compose, layered MVVM, standard Android libraries (see [Technology stack](../03-technical-specs/technology-stack.md)) |
| Reasoning | All required platform features are first-class in native Android. No second platform is in scope, so a cross-platform layer adds cost without benefit |
| Consequences | The Android Developer role needs Kotlin skills. Platform changes (permissions, notification rules) are followed directly |
| Revisit when | The team's skills favour another option, or another platform becomes necessary |

## ADR-13 APK distribution and update channel

| Field | Content |
|---|---|
| Status | Deferred |
| Context | The app is distributed as an APK. A store-installed app is updated by the store. A sideloaded APK is not. The channel also decides who can install, how users are warned, and whether Google Play services behaviour changes |
| Options | Direct download from a project page or repository release with a published checksum. Google Play closed or internal testing. A mix |
| Decision | The client is distributed as a signed APK. The channel is selected during delivery. Whichever channel is chosen, the app includes the forced-update check described in [Application architecture](application-architecture.md#forced-update) |
| Needs | Distribution owner, hosting of the APK, signing key custody, update announcement method |

## ADR-14 PHP 8.4.1 minimum

| Field | Content |
|---|---|
| Status | Accepted |
| Context | The baseline allowed PHP 8.3 (OD-08). The committed lock file holds Symfony 8 packages that require PHP 8.4.1 |
| Options | Require PHP 8.4.1. Re-resolve dependencies to versions that support 8.3 |
| Decision | Require PHP 8.4.1 or later in development, CI, staging and production |
| Reasoning | Keeps the tested lock file and avoids downgrading dependencies |
| Consequences | The server image must provide PHP 8.4.1 or later. OD-08 is replaced by this record |
| Revisit when | The chosen operating system cannot provide it |

## Implementation decisions

These are selections and verifications made during delivery. They do not reopen architecture approval.

| ID | Item | Recommendation or options | Owner role | Needed by |
|---|---|---|---|---|
| OD-01 | Backend hosting provider, region and budget | One VPS (ADR-11). Select provider and compare cost, latency to Nigeria, backups, and acceptability of hosting abroad | Project Lead, System Architect | Phase 1 |
| OD-02 | Domain name: owner and cost | Needed for the API's HTTPS certificate | Project Lead | Phase 1 |
| OD-03 | Transactional email provider, or institutional mail | Needed for verification and reset | System Architect | Phase 1 |
| OD-04 | Places source for manual location | Bundled list of Nigerian places, or a geocoding provider. The endpoint contract is the same | Backend Developer, Data Analyst | Phase 1 |
| OD-05 | Confirm Open-Meteo fits (non-commercial) and check Nigerian accuracy | Compare with reference observations if available | Data Analyst | Start of Phase 1 |
| OD-06 | Firebase spike: current Android registration API (token or installation identifier), server request format (including the Android configuration for timely user-visible messages), data message limits, priority behaviour, registration refresh interval | Spike report | Android Developer, Backend Developer | Phase 1 |
| OD-07 | Package compatibility with Laravel 13: Firebase server library, MySQL minimum version, others | Confirm on project creation. Fall back to direct HTTP calls | System Architect | Phase 1 |
| OD-08 | PHP version available from the chosen operating system | Must provide 8.4.1 or later (ADR-14) | System Architect | Phase 1 |
| OD-09 | Air-quality display scale and wording | US AQI by default (ASSUMPTION) | Data Analyst | Phase 6 |
| OD-10 | Sign-off on band edges and alert thresholds | Review against authoritative sources | Data Analyst, AI/ML Engineer | Phase 6 |
| OD-11 | Privacy: registration and impact assessment thresholds, cross-border transfer rules, breach deadline, minimum account age | Counsel or supervisor review | Business Analyst, Project Lead | Phase 2, before launch |
| OD-12 | Confirm retention periods | Baseline values in [Data architecture](data-architecture.md#4-data-retention) | Business Analyst | Phase 2 |
| OD-13 | Who owns infrastructure and CI/CD | DevOps Engineer role. Confirm capacity | Project Lead | Phase 1 |
| OD-14 | Course deadline and team availability | Needed to size the plan | Project Lead | Phase 1 |
| OD-15 | Uptime monitor and optional error tracker | Free options, limits UNVERIFIED | System Architect | Phase 8 |
| OD-16 | Access token lifetime (90 days default, ASSUMPTION) and whether critical alerts may bypass quiet hours (default no) | Review with security | System Architect, Security Engineer | Phase 2 |
| OD-18 | Minimum SDK, target devices and whether the target audience has Google Play services | Check device coverage for the intended users | Android Developer, Business Analyst | Phase 1 |
| OD-19 | APK distribution channel and update mechanism | ADR-13 | Project Lead, DevOps Engineer | Phase 1 |
| OD-20 | Email verification and password reset mechanism | Signed email links that open minimal server-rendered pages. Alternatives: in-app one-time codes, or Android app links | System Architect, Security Engineer | Phase 1 |
| OD-21 | Release signing key custody and backup | Offline key, documented backup, two custodians | Project Lead, DevOps Engineer | Phase 1 |
| OD-22 | Fallback for devices without push (periodic fetch) | FUTURE. Not in the MVP | System Architect | After Phase 7 |
| OD-23 | Languages | English only is assumed | Business Analyst | Phase 1 |
| OD-24 | Whether cached data may be shown after the token expires | Default: no. The cache is cleared with the token | Security Engineer | Phase 2 |
| OD-25 | Repository layout for backend, Android app and documentation | One repository with `android/`, `backend/` and `docs/` | System Architect | Phase 1 |
