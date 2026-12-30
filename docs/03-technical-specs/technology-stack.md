# Technology stack

Status tags are defined in the [root README](../README.md#status-tags). Versions marked UNVERIFIED must be confirmed when the projects are created.

## 1. Backend

| Component | Choice and version | Why | Alternatives not chosen | Dependencies |
|---|---|---|---|---|
| Framework | Laravel ^13.0 | One framework gives routing, Eloquent, scheduler, queues, validation, policies and test tooling | Laravel 12: bug fixes ended 13 Aug 2026. Django or Express: no benefit, adds a stack | PHP, Composer 2 |
| Language | PHP 8.4.1 or later on the 8.4 series (OD-08) | Required by the locked dependencies, and inside Laravel 13's supported range of 8.3 to 8.5 | 8.5: newest, package support UNVERIFIED | Extensions listed in [Deployment](../04-operations/deployment.md#server-requirements) |
| API style | JSON over HTTPS, REST conventions, versioned under `/api/v1` | Native to Laravel and simple for a mobile client | GraphQL: unnecessary | HTTPS |
| Authentication | Laravel Sanctum personal access tokens, one per installation | Documented mobile pattern, revocable, hashed at rest | JWT, OAuth: not needed. Cookie sessions: not suited to a mobile client | Sanctum |
| Account flows | Laravel primitives: hasher, password broker, email verification, throttling | Avoids a package whose Laravel 13 compatibility is UNVERIFIED | Headless auth package, hand-rolled crypto | Mail provider |
| Database | MySQL 8.4 LTS (minimum for Laravel 13 UNVERIFIED) | Relational data with clear constraints | PostgreSQL, SQLite, MongoDB | InnoDB, utf8mb4 |
| Migrations and ORM | Laravel migrations and Eloquent | Single source of schema | Raw SQL schemas | MySQL |
| Cache | `database` driver in the MVP | No extra infrastructure. Lock support to be confirmed (UNVERIFIED) | Redis: scale step | MySQL |
| Queue | `database` driver with Supervisor-managed `queue:work` | One datastore, ample for expected volume | Redis and Horizon: later | Supervisor |
| Scheduler | Laravel Scheduler, one cron entry running `schedule:run` every minute | Official mechanism | One cron line per task | cron |
| Push sender | FCM HTTP v1 from the backend. Library: a Firebase server library for Laravel, or direct HTTP calls (compatibility UNVERIFIED) | Preferred provider | Self-hosted push | Firebase project, service account |
| Weather | Open-Meteo Forecast API | See [External services](external-services.md) | See there | Internet egress |
| Air quality | Open-Meteo Air Quality API, optional | Same provider, separate endpoint and model | n/a | Same |
| Model training and serving | Open (OD-29, OD-33) | See [Recommendation model](../02-architecture/recommendation-model.md) | n/a | n/a |
| Language model | Optional, not in the MVP (OD-34) | Templates are sufficient | n/a | n/a |
| Testing | PHPUnit through Laravel's test tooling, MySQL in CI | Built in | Pest: preference only | PHPUnit |
| Web server | Nginx with PHP-FPM | Standard for Laravel | Apache | Linux |
| Utility pages | Minimal server-rendered pages for email verification result, password reset form and privacy notice (OD-20) | Needed by emailed links | In-app one-time codes or Android app links | Blade views |

## 2. Android app (ADR-12)

| Component | Choice | Why | Alternatives not chosen |
|---|---|---|---|
| Language | Kotlin | Primary Android language | Java |
| UI toolkit | Jetpack Compose | Current Android UI toolkit, less boilerplate for state-driven screens | XML views |
| Architecture | Layered MVVM with repositories, view models from AndroidX | Standard, testable | Single-layer screens |
| Navigation | AndroidX navigation for Compose | Standard | Custom navigation |
| Networking | An HTTP client and a REST wrapper from the common Android ecosystem, HTTPS only | Mature and widely used | Hand-written HTTP |
| JSON | One serialisation library, ignoring unknown fields | Additive API changes must not break installed apps | Manual parsing |
| Asynchronous work | Kotlin coroutines | Standard | Callbacks |
| Push | Firebase Cloud Messaging SDK | Required for FCM | n/a |
| Location | Platform or Google Play services one-shot location request, approximate permission only | Meets the 0.1 degree cell need | Continuous location updates |
| Token storage | A symmetric key in the Android Keystore encrypts the token. The ciphertext is stored in app-private storage | The Jetpack security-crypto library is deprecated, and Android guidance is to use the Keystore directly (verified). Whether to use a wrapper library such as Tink is open | Plain preferences |
| Local data | App-private files or a key-value store for the last-response cache and local settings | A relational database is not needed for a few cached responses | Room database |
| Dependency injection | None initially. Constructor injection | Avoid framework weight until needed | A DI framework |
| Background work | None in the MVP. WorkManager only if a polling fallback is adopted later (OD-22) | No background polling in the MVP | Periodic polling |
| Testing | JUnit unit tests, instrumented and Compose UI tests, a mock web server for API tests | Standard | n/a |
| Build | Gradle with build variants `debug`, `staging`, `release` | Standard | n/a |
| Minimum and target SDK | To be selected (OD-18). Target is the latest stable at project start | n/a | n/a |

## 3. Delivery tooling

| Component | Choice |
|---|---|
| Version control | Git and GitHub |
| CI | GitHub Actions. Backend tests with a MySQL service. Android build, unit tests and signing (see [Deployment](../04-operations/deployment.md)) |
| Hosting | Provisional: one Linux VPS (ADR-11) |
| Logging and monitoring | Laravel daily logs, `failed_jobs`, queue monitor, external uptime check on `/health` |

## 4. Verification log

Sources are listed in [External services](external-services.md#4-references). Access date for the research: 21 December 2026 unless noted.

| Item | Source type | Status |
|---|---|---|
| Laravel 13 current major, PHP 8.3 to 8.5, Laravel 12 support dates | Laravel release notes | Verified |
| Breeze and Jetstream no longer receive updates | Laravel release notes | Verified |
| Laravel 13 server requirements, optimisation, restart after deploy, built-in health route | Laravel 13 deployment documentation | Verified |
| Sanctum: mobile token issuing and revocation, SHA-256 hashing, no expiry by default, configurable expiration | Sanctum documentation | Verified |
| Queue retry timing, unique jobs, Supervisor, queue monitor | Laravel queue documentation and secondary articles | Partly verified |
| Scheduler: single cron entry, overlap protection, one-server lock on cache | Laravel scheduling documentation (older versions) and articles | Verified for older versions. Assumed unchanged in 13 |
| Android notification runtime permission (API 33), off by default for new installs on Android 13 and higher | Android developer documentation | Verified |
| Android approximate location, coarse-only permission, no background location needed | Android developer documentation | Verified |
| `androidx.security-crypto` deprecated, use the Keystore directly | Android reference and secondary articles | Verified (deprecation). Wrapper library choice open |
| FCM on Android: high priority delivers immediately and must result in a user-visible notification, time-to-live range, registration inactive for 270 days expires | Firebase documentation | Verified |
| FCM registration and server request formats are changing (installation identifier based registration, an Android configuration variant for timely user-visible messages) | Firebase documentation | Verified that change exists. Exact current calls UNVERIFIED (spike, OD-06) |
| FCM needs Google Play services on the phone | General Android knowledge | UNVERIFIED in this research |
| Open-Meteo limits, licence, air-quality resolution | Provider terms and documentation | Verified |
| Nigeria Data Protection Act 2023 and 2025 Directive dates | Regulator and law-firm summaries | Verified at summary level |
| OWASP Top 10:2025 | OWASP | Verified |
| Vercel does not suit persistent workers | Vercel guide | Verified |
| Firebase server library compatibility with Laravel 13, MySQL minimum version, hosting prices, FCM quotas, Open-Meteo accuracy for Nigeria | none | UNVERIFIED |
| Android Play Protect behaviour and sideloading steps on target devices, OEM background restrictions | none | UNVERIFIED |
