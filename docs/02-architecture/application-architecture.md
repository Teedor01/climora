# Application architecture: Android app

This document describes the Android client. The client framework and language are **approved** (see [ADR-12](architecture-decisions.md#adr-12-native-android-client-technology)). It covers platform behaviour for permissions, notifications and location. Diagram: [Android app architecture](../diagrams/03-android-app-architecture.md).

## Platform targets and build

| Item | Decision |
|---|---|
| Client type | Native Android app distributed as an APK (DECISION: project direction) |
| Language and UI toolkit | Kotlin with Jetpack Compose (ADR-12) |
| Minimum SDK | Implementation decision (OD-18). Notification channels exist from Android 8.0 (API 26), which is the lowest level that avoids compatibility branches for channels |
| Target SDK | The latest stable API level when the project starts (UNVERIFIED which) |
| Build variants | `debug` (developer), `staging` (staging backend and staging Firebase project), `release` (production). Each variant has its own base URL and Firebase configuration |
| Signing | Release APKs are signed with a release key kept offline and backed up. Losing the key prevents updates to installed apps (see [Release process](../06-delivery/release-process.md)) |
| Shrinking | Code shrinking and obfuscation enabled for release builds |

## Declared permissions

| Permission | Why | Notes |
|---|---|---|
| Internet access | API calls | Normal permission. HTTPS only |
| Network state | Detect offline state to choose between a retry and cached data | Normal permission. Optional |
| `POST_NOTIFICATIONS` | Show notifications on Android 13 (API 33) and higher | Runtime permission. Off by default for new installs on Android 13 and higher (verified in Android documentation) |
| `ACCESS_COARSE_LOCATION` | One-shot approximate location | Runtime permission. Only this location permission is declared |

Not declared: precise location, background location, contacts, storage, camera, microphone, or any permission to ignore battery optimisation.

## Architecture pattern

The app uses layered MVVM with repositories.

| Layer | Responsibility |
|---|---|
| Screens | Render UI state and send user actions to view models. No network or storage code |
| View models | Hold UI state per screen, call repositories, start permission flows |
| Repositories | One per resource (dashboard, briefing, alerts, notifications, preferences, location, account). Decide between network and cache |
| API client | HTTP calls, authentication header, error mapping |
| Local stores | Encrypted token store, last-response cache, local settings |
| Platform services | Messaging service, notification manager, permission requests, location request |

Dependencies point downwards. A dependency injection framework is not selected. Constructor injection is used first, and a framework is adopted only if wiring becomes a maintenance problem.

## Screens and navigation

| Screen | Module | Data source | States handled |
|---|---|---|---|
| Sign-in, register, verify email, reset password | Identity | `/auth/*`, `GET /me` | Validation errors, unverified account, throttled, offline |
| Home | Home Dashboard | `GET /dashboard` | Loading, no location, no data yet, stale, expired, error, offline |
| Briefing | Daily Briefing | `GET /briefings/{date}` | No briefing for the date, generation failed, partial, error, offline |
| Alerts | Smart Alerts | `GET /alerts`, `GET /alert-rules`, `PATCH /alert-rules/{id}` | Empty history, failed-push marker, push not enabled |
| Notification inbox | Smart Alerts | `GET /notifications` and related endpoints | Empty, paging, error |
| My Environment | My Environment | `GET /environment` | Air quality unavailable or disabled, offline |
| Settings: profile, location, notifications, display, privacy | Settings | `/me`, `/location`, `/places`, `/preferences`, `/push-registration` | Permission denied, unsupported, validation errors |
| Update required | All | `GET /app-config`, `426` responses | Blocking |

Navigation has five top-level destinations (Home, Briefing, Alerts, My Environment, Settings). A notification tap opens Alerts.

## State, caching and offline behaviour

| Topic | Decision |
|---|---|
| UI state | Each screen exposes one state object with these cases: loading, content, empty, error, stale, expired, offline |
| Single source of truth | The repository returns cached data immediately when it exists and refreshes in the background |
| Cache content | The last successful response for each resource, in app-private storage that is excluded from backups |
| Freshness on the device | The device recomputes age from `fetched_at` each time it shows data. Over 90 minutes it shows the stale state. Over 6 hours it shows the expired state, as the server does |
| When the network fails | Show cached data with its age and an offline marker. If no cache exists, show an error state with retry |
| When the cache is cleared | When the token is cleared by sign-out, by a `401` response, or by account deletion. Cached data is never shown to a signed-out user (OD-24) |
| Background refresh | None in the MVP. Data refreshes when the user opens or resumes the app. Alerts reach the user by push, not by app polling |

## API communication

| Item | Decision |
|---|---|
| Transport | HTTPS only. Cleartext traffic is disabled in the network security configuration. Certificate pinning is not used initially because certificate rotation would then lock out installed apps (revisit if the threat model changes) |
| Base URL | Per build variant |
| Headers | `Authorization: Bearer <token>`, `Accept: application/json`, `X-App-Version` with the version name and code |
| Timeouts | 3 seconds to connect and 10 seconds in total (ASSUMPTION) |
| Retries | `GET` requests retry once on a network error. Other requests are not retried automatically |
| Parsing | Unknown fields are ignored so that additive API changes do not break installed apps |
| Library | An HTTP client and a JSON serialisation library from the standard Android ecosystem (see [Technology stack](../03-technical-specs/technology-stack.md)) |

Error mapping:

| Response | App behaviour |
|---|---|
| `401 unauthenticated` | Clear token and cache, show sign-in |
| `403 email_unverified` | Show the verification screen |
| `404 not_found` | Show the empty or error state for that resource |
| `409 location_required` | Show the location prompt |
| `422 validation_failed` | Map `details` onto form fields |
| `426 app_update_required` | Show the blocking update screen |
| `429 rate_limited` | Show a retry-after message |
| `503 weather_unavailable` | Show the "weather data unavailable" state |
| `503 briefing_unavailable` | Say the briefing could not be generated and offer retry. A cached briefing is shown only with its date. Never show it as today's |
| Other 5xx or network failure | Show cached data with a notice, or an error state with retry |

## Permissions and location

**Notifications.** Nothing is requested at launch. The Enable notifications control explains what will be sent and then requests `POST_NOTIFICATIONS` on Android 13 and higher. If the user denies, all notification channels of the app are blocked until the user allows them in system settings, and the app shows a banner that explains how. On every resume the app checks whether notifications are enabled and whether each channel is still enabled, and shows the result in Settings. On earlier Android versions the permission is granted at install, but the user can still disable notifications in system settings, so the same check applies.

**Location.** Only `ACCESS_COARSE_LOCATION` is declared. Android documents that approximate location is accurate to about 3 square kilometres, which is sufficient for Climora's 0.1 degree cells, and that apps can request it without background location access (verified in Android documentation). The app:

1. Requests the permission only when the user taps Use my location.
2. Makes one location request. It never watches location continuously and never requests background location.
3. Rounds coordinates to two decimals before sending them (the server rounds again).
4. Sends the device's timezone name with the location.
5. If the user denies, offers manual place selection. After repeated denials the system stops showing the dialog, so the app shows how to open its settings page.
6. If the user grants "only this time" or while-in-use access, the stored location on the server is still used for background work. The app does not need the permission again until the user wants to refresh the location.

## Notification handling

The messaging service receives FCM data messages, builds a notification on the right channel and opens the Alerts screen on tap. Registration, payload, channels and failure behaviour are specified in [Notification system](../03-technical-specs/notification-system.md).

## Alerts on the device

The Alerts screen shows the phase, guidance, validity and update time. A newer push with the same replacement tag replaces the older notification. Empty lists never say conditions are safe, and stale data is shown as alerting paused.

## Recommendations on the device

The app runs no model and no language model. It displays the items the backend returns, in order. It never receives model scores.

## Forced update

At launch, and whenever the API returns `426`, the app compares its version with the server's minimum supported version from `GET /app-config` and, if it is too old, shows a blocking screen with the update instructions. This is needed because an APK installed outside a store is not updated automatically (ASSUMPTION about the distribution channel, see OD-19).

## Accessibility and presentation

Screens use the platform's screen-reader support with content descriptions, touch targets of at least 48 dp, system font scaling, and sufficient colour contrast. Severity is shown by icon and text, never by colour alone. Respecting system dark mode is PROPOSED.

## Package structure

```text
app/
  data/
    api/            API client, DTOs, error mapping
    cache/          last-response cache
    security/       token store (Keystore-backed)
    repository/     repositories per resource
  domain/           small UI-independent models and freshness calculation
  ui/
    home/  briefing/  alerts/  environment/  settings/  auth/  update/
    components/     shared composables: freshness badge, state panels, severity badge
    navigation/
  push/             messaging service, notification channels, notification builder
  location/         permission flow and one-shot location request
  config/           build variants, base URLs, app version
```

## Open items

OD-18 (minimum SDK and device coverage), OD-19 (distribution and update mechanism), OD-20 (email verification and reset mechanism), OD-24 (cached data after token expiry). See [implementation decisions](architecture-decisions.md#implementation-decisions).
