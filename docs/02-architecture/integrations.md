# Integrations

This document describes how Climora integrates with external systems. Service terms, limits and verification status are in [External services](../03-technical-specs/external-services.md).

## 1. Integration principles

| Principle | Detail |
|---|---|
| Backend only | The Android app never calls Open-Meteo, FCM's send API or the email provider. Only backend adapters and jobs do |
| Adapters | Each external system sits behind a small interface that returns plain data objects |
| One attempt per call | Adapters make a single attempt with explicit timeouts. Retries belong to the queued job, so retry behaviour is visible and bounded in one place |
| Validate everything | Provider responses are validated before storage |
| No secret in the client | Provider credentials live in server configuration only. The Firebase configuration in the APK is public project identification, not a send credential |

## 2. Integration summary

| System | Direction | Used for | Failure strategy |
|---|---|---|---|
| Open-Meteo Forecast API | Backend to provider | Current conditions and 48 hour hourly forecast per cell | Last snapshot stays in use, job retries, data ages to stale then expired |
| Open-Meteo Air Quality API | Backend to provider | Optional modelled air quality per cell | Air quality hidden. Weather unaffected |
| Firebase Cloud Messaging | Backend to FCM, FCM to phone | Alert push messages | Retry transient errors until 30 minutes after creation. Deactivate invalid registrations. Inbox unaffected |
| Email provider | Backend to provider | Verification and password reset email | Queued mail with 3 tries and backoff. The app offers a throttled resend. Failed mail appears in `failed_jobs` |
| Places source | Backend internal or to a provider | Manual location selection | Implementation decision (OD-04). If a geocoder is chosen and fails, the user can use the phone location instead |
| Recommendation model | Backend internal, or an internal service (OD-29) | Label scores for briefings | `503 briefing_unavailable`. Weather and alerts unaffected |
| Language model (optional, not in the MVP) | Backend to model (OD-34) | Rephrasing predictions | Template text |
| Google Play services | On the phone | Delivers FCM messages and provides the location service | If absent, push is unavailable and the app relies on the inbox (see [Notification system](../03-technical-specs/notification-system.md#devices-without-google-play-services)) |

## 3. Open-Meteo

| Item | Decision |
|---|---|
| Endpoints | Forecast API for current and hourly data. Air Quality API for air quality |
| Access | No API key on the free non-commercial tier. Credentials, if a paid plan is adopted, live in `config/services.php` and the server environment |
| Location sent | The cell centre, not the user's stored coordinates |
| Units and time | Metric units and UTC timestamps are requested explicitly, so the adapter converts nothing |
| Variables | Current: temperature, apparent temperature, relative humidity, precipitation, wind speed and gusts, UV index, weather code, day flag. Hourly for 48 hours: the same plus precipitation probability. Exact parameter names are confirmed against the provider documentation in Phase 5 (UNVERIFIED here) |
| Attribution | The licence requires credit. The app shows a short credit line on weather and air-quality screens |
| Commercial use | Not allowed on the free tier |

### Adapter contract

| Adapter | Input | Output | Errors |
|---|---|---|---|
| `WeatherProvider` | Cell coordinates | A `WeatherReading` object: current values and 48 hourly entries | `ProviderUnavailable`, `InvalidProviderPayload` |
| `AirQualityProvider` | Cell coordinates | An `AirQualityReading` object: current values, model name, grid size | Same |

### Call budget (ASSUMPTION arithmetic)

If each active cell is refreshed hourly, daily calls equal active cells times 24. With 50 active cells that is 1,200 calls per day against a free allowance under 10,000. If air quality is refreshed every 6 hours add active cells times 4. App usage adds zero provider calls. These are design figures on assumed usage, not provider guarantees.

| Safeguard | Detail |
|---|---|
| Staggering | Refresh jobs are spread across the interval and run one at a time per worker |
| Daily counter | A cache counter records provider calls per UTC day. A soft cap (default 5,000, half the free daily allowance, ASSUMPTION) pauses refreshes and logs an error |
| Provider throttling | An HTTP 429 releases the job for the provider's retry delay if given, otherwise 5 minutes |

### Failure handling

Retry settings belong to the job: 3 tries with backoff of 1, 5 and 15 minutes (ASSUMPTION).

| Condition | Detection | Response | Retry |
|---|---|---|---|
| Timeout, network error, 5xx | `ProviderUnavailable` | Attempt fails, last snapshot stays in use | Yes, with backoff |
| 429 | Status code | Job released with delay, warning logged | Yes |
| Other 4xx | Status code | Error logged. Indicates a Climora bug or a changed API | No |
| Invalid or implausible payload | Validation | Snapshot rejected, warning logged | No for the same payload. The next cycle fetches again |
| Partial payload | Missing optional fields | Stored with nulls. Briefing marked partial | n/a |
| All attempts exhausted | `failed_jobs` row | Error logged. Data ages into stale, then expired | Next scheduled cycle |

No circuit breaker is built. Backoff and the daily cap are enough at this scale.

### Fallback

There is no automatic fallback provider in the MVP. A second free provider differs in units, models, quotas and licence terms, and switching mid-day could make alert values jump. The interface allows a second implementation and a configuration setting selects the active one. Revisit if the provider is unavailable for more than 6 hours more than twice in a month, or if the project becomes commercial.

## 4. Firebase Cloud Messaging

The backend sends alert messages through the FCM HTTP v1 API with a service account (UNVERIFIED in this documentation set, to be confirmed in the Firebase server documentation). Message format, registration lifecycle and failure behaviour are specified in [Notification system](../03-technical-specs/notification-system.md).

## 5. Email

Account email (verification and password reset) is sent through a transactional email provider or an institutional mail server. The choice is open (OD-03). Mail is queued on the `default` queue.

## 6. Places source for manual location

`GET /api/v1/places` is backed either by a bundled list of Nigerian places or by a geocoding provider (OD-04). The endpoint contract is the same in both cases.
