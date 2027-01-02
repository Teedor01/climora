# API specification

The JSON API under `/api/v1` is the only interface between the Android app and the backend. Provider keys never reach the app, because all provider calls happen in background jobs. Authentication details are in [Authentication](authentication.md).

## 1. Conventions

| Topic | Rule |
|---|---|
| Base path and format | `/api/v1`, JSON, UTF-8, `Accept: application/json` |
| Resource style | Plural nouns. `GET` reads, `POST` creates, `PUT` replaces a singleton, `PATCH` changes fields, `DELETE` removes |
| Authentication | `Authorization: Bearer <token>`. Tokens are Sanctum personal access tokens. No cookies, no CSRF |
| Client identification | `X-App-Version: <name> (<code>)` is required on every API request. Missing or malformed values return `400 invalid_request`. The header is client-supplied and is not a security control |
| Success envelope | `{ "data": ..., "meta": ... }`. `meta` is present only when it carries something |
| Instants | ISO 8601 in UTC with a `Z` suffix, for example `2026-12-22T09:30:00Z` |
| Local dates and times | A local date is `YYYY-MM-DD` and a local time is `HH:MM`, always beside an explicit `timezone` field |
| Units | Values come back in the signed-in user's chosen units, and the response states them in `units`. Conversion happens in one server-side place |
| Pagination | `page` and `per_page` (default 20, maximum 50). `meta.pagination` holds `page`, `per_page`, `total`, `last_page` |
| Versioning | Version in the URL. Within v1 only additive changes are made. A breaking change creates `/api/v2`. Because installed apps are not updated automatically, v1 stays available until the minimum supported app version moves past it |
| Cross-origin | No CORS headers. There is no browser client |
| Idempotency | `PUT`, `PATCH` and `DELETE` are idempotent. Registering a push registration is an upsert |
| Ownership | Resource ids belong to the signed-in user. Another user's id returns 404, so existence is not revealed |
| Unknown fields | Clients ignore unknown response fields. The server ignores unknown request fields only where stated |
| Model outputs | No score, probability, confidence, model version or evaluation value appears in any response. Responses are built from explicit field lists, never by serialising a database row |
| Verified accounts | Data and settings endpoints require a verified email address and return `403 email_unverified` otherwise. These work while unverified: the authentication group, `app-config`, `GET /me`, `DELETE /me` and `DELETE /push-registration` |

## 2. Endpoints

Auth column: Public means no token. Token means a valid bearer token. Every Token endpoint also returns `401` when the token is missing, invalid or expired, `426` when the app version is unsupported and `429` when throttled, so those are not repeated. Limits are per user per minute unless stated, and are ASSUMPTIONS.

### Authentication and application

| Method | Endpoint | Purpose | Auth | Request | Success | Other errors | Limit |
|---|---|---|---|---|---|---|---|
| GET | `/api/v1/app-config` | Minimum and latest app version, maintenance flag | Public | none | 200 `data`: `min_supported_version`, `latest_version`, `maintenance` | none | 30 per IP |
| POST | `/api/v1/auth/register` | Create an account | Public | Body: name, email, password, password_confirmation, accept_privacy, device_name | 201 `data`: token, expires_at, user (`email_verified` false). The token only unlocks the verification flow until the address is verified | 422 | 5 per IP |
| POST | `/api/v1/auth/login` | Sign in and issue a token | Public | Body: email, password, device_name | 200 `data`: token, expires_at, user | 422 generic failure | 5 per email and IP |
| POST | `/api/v1/auth/logout` | Revoke this installation's token and push registration | Token | none | 204 | none | 10 |
| POST | `/api/v1/auth/email/resend` | Send a new verification code | Token | none | 202 | none | 3 per hour, 1 per 60 s, 10 per day |
| POST | `/api/v1/auth/email/verify` | Verify the email with a code | Token | Body: code | 204, also when already verified | 422 `invalid_or_expired_code` | 10 per IP |
| POST | `/api/v1/auth/forgot-password` | Send a password reset code | Public | Body: email | 202 with `data.request_id`, same whether or not the email exists | 422 | 5 per IP |
| POST | `/api/v1/auth/reset-password` | Set a new password with a code | Public | Body: request_id, code, password, password_confirmation | 204. All tokens are revoked | 422 `invalid_or_expired_code` or `validation_failed` | 10 per IP |

Verification and reset use codes typed into the app (OD-20). See [Authentication](authentication.md#3-email-verification-and-password-reset). Passwords need at least 8 characters.

Current implementation note (1 January 2027): registration, sign-in, sign-out, email-verification resend, forgot-password, password change, app configuration and profile retrieval are present in the backend, but verification and reset still use emailed links and the password minimum is still 10. `email/verify`, `reset-password` and `request_id` are not built. Other endpoints are planned unless the backend implementation log records them.

### Home, weather, briefing, alerts

| Method | Endpoint | Purpose | Auth | Request | Success | Other errors | Limit |
|---|---|---|---|---|---|---|---|
| GET | `/api/v1/dashboard` | Home screen data | Token | none | 200 `data`: location, units, conditions, summary, indicators, briefing_preview, active_alerts, air_quality, freshness | 409 `location_required` | 60 |
| GET | `/api/v1/weather` | Current conditions and next 24 hours | Token | none | 200 `data`: current, hourly, freshness | 409 `location_required`. 503 `weather_unavailable` when no snapshot exists | 60 |
| GET | `/api/v1/environment` | My Environment | Token | none | 200 `data`: outdoor, air_quality (null unless enabled) | 409 `location_required` | 60 |
| GET | `/api/v1/briefings/{date}` | Briefing for a local date. `today` is accepted | Token | Path: date | 200 `data`: briefing | 404 no briefing exists. 409 `location_required`. 422 bad date. 503 `briefing_unavailable` or `weather_unavailable` | 60 |
| GET | `/api/v1/alerts` | Upcoming and active alerts | Token | none | 200 `data`: [alerts](#alerts-payload), `meta.freshness` | none | 60 |
| GET | `/api/v1/alert-rules` | Rules and allowed bounds | Token | none | 200 `data`: rules with `min` and `max` for the threshold | none | 60 |
| PATCH | `/api/v1/alert-rules/{id}` | Change a rule | Token | Body: enabled, threshold_value, cooldown_minutes (any subset) | 200 `data`: rule | 404. 422 outside bounds | 30 |

### Notifications and push registration

| Method | Endpoint | Purpose | Auth | Request | Success | Other errors | Limit |
|---|---|---|---|---|---|---|---|
| GET | `/api/v1/notifications` | Inbox and history | Token | Query: page, per_page, unread | 200 `data` list with pagination | 422 | 60 |
| GET | `/api/v1/notifications/unread-count` | Unread count | Token | none | 200 `data.count` | none | 120 |
| PATCH | `/api/v1/notifications/{id}` | Mark read or unread | Token | Body: read (boolean) | 200 `data`: notification | 404. 422 | 60 |
| POST | `/api/v1/notifications/read-all` | Mark all read | Token | none | 204 | none | 10 |
| DELETE | `/api/v1/notifications/{id}` | Delete one history item | Token | none | 204 | 404 | 30 |
| PUT | `/api/v1/push-registration` | Register or update this installation's FCM registration | Token | Body: registration_id, app_version, notifications_enabled | 200 `data`: registration state | 422 | 10 |
| DELETE | `/api/v1/push-registration` | Remove this installation's registration | Token | none | 204 | none | 10 |

### Preferences, account, location

| Method | Endpoint | Purpose | Auth | Request | Success | Other errors | Limit |
|---|---|---|---|---|---|---|---|
| GET | `/api/v1/preferences` | Read preferences | Token | none | 200 `data`: preferences | none | 60 |
| PATCH | `/api/v1/preferences` | Change preferences | Token | Body: any of temperature_unit, wind_unit, time_format, push_enabled, quiet_hours_enabled, quiet_start, quiet_end, min_notify_severity, air_quality_enabled | 200 `data`: preferences | 422 | 30 |
| GET | `/api/v1/me` | Profile and verification state | Token | none | 200 `data`: id, name, email, timezone, email_verified | none (also reachable while unverified) | 60 |
| PATCH | `/api/v1/me` | Change profile | Token | Body: name, timezone | 200 `data`: profile | 422 | 30 |
| POST | `/api/v1/me/password` | Change password | Token | Body: current_password, password, password_confirmation | 204. Other installations' tokens are revoked | 422 | 5 |
| DELETE | `/api/v1/me` | Request account deletion | Token | Body: password | 202, deletion queued | 422 on wrong password | 3 per hour |
| GET | `/api/v1/me/export` | Download own data as JSON (no model outputs) | Token | none | 200 JSON | none | 3 per hour |
| GET | `/api/v1/location` | Saved location | Token | none | 200 `data`: location, or `null` | none | 60 |
| PUT | `/api/v1/location` | Set or replace the location | Token | Body: latitude, longitude, source (`phone` or `manual`), consent (true when source is `phone`), place_name (optional), timezone | 200 `data`: location | 422 for invalid coordinates, missing consent or unknown timezone | 10 |
| DELETE | `/api/v1/location` | Remove the location and withdraw location consent | Token | none | 204. Alert states reset | none | 10 |
| GET | `/api/v1/places` | Search places for manual selection | Token | Query: q (at least 2 characters) | 200 `data`: name, region, latitude, longitude, timezone | 422 | 30 |

### Utility

| Method | Endpoint | Purpose | Auth | Success | Limit |
|---|---|---|---|---|---|
| GET | `/health` | Uptime check | Public | 200 `status` ok, or 503 degraded | Ping rate (ASSUMPTION) |

The `/api/v1/places` endpoint is backed by either a bundled list of Nigerian places or a geocoding provider (OD-04). The contract does not change either way.

## 3. Core payloads

Single resource:

```json
{ "data": { "id": 42, "title": "Heat warning", "severity": "warning",
            "read_at": null, "created_at": "2026-12-22T09:30:00Z" } }
```

Collection with pagination:

```json
{ "data": [ { "id": 42 } ],
  "meta": { "pagination": { "page": 1, "per_page": 20, "total": 57, "last_page": 3 } } }
```

Sign-in response:

```json
{ "data": { "token": "<opaque token>", "expires_at": "2027-03-22T09:30:00Z",
            "user": { "id": 7, "name": "A User", "email": "user@example.com",
                      "email_verified": true } } }
```

App configuration response:

```json
{ "data": { "min_supported_version": "1.0.0", "latest_version": "1.0.0", "maintenance": false } }
```

### Freshness object

Present on every weather-derived response.

| Field | Meaning |
|---|---|
| `observed_at` | Provider time of the data, UTC |
| `fetched_at` | When Climora stored it, UTC |
| `age_minutes` | Minutes since `fetched_at` at response time |
| `state` | `fresh`, `stale` or `expired` (thresholds in [Data architecture](../02-architecture/data-architecture.md#2-weather-data-pipeline)) |

### Dashboard fields

| Field | Content |
|---|---|
| `location` | place_name, timezone |
| `units` | temperature, wind, time_format |
| `conditions` | temperature, apparent_temperature, humidity, wind_speed, wind_gust, precipitation_probability, uv_index, condition class, is_day |
| `summary` | Headline text, expected high and low for the local day, rain chance, computed from the stored hourly forecast |
| `indicators` | Derived conditions with level and label |
| `briefing_preview` | `state` (`available`, `not_yet_generated` or `unavailable`), local_date and up to three top items. A failure here does not fail the dashboard |
| `active_alerts` | Upcoming and active alerts in the [alerts payload](#alerts-payload) shape |
| `air_quality` | Summary with `model` and `grid_km`, or `null` when disabled or unavailable |
| `freshness` | As above |

### Briefing payload

```json
{ "data": { "local_date": "2026-12-26", "timezone": "Africa/Lagos", "status": "complete",
            "generated_at": "2026-12-26T04:30:00Z",
            "items": [ { "type": "recommendation", "label": "hydrate",
                         "category": "hydration", "priority": 2,
                         "text": "<approved template text>" } ],
            "freshness": { "observed_at": "2026-12-26T04:00:00Z", "fetched_at": "2026-12-26T04:05:00Z",
                           "age_minutes": 25, "state": "fresh" } } }
```

| Field | Meaning |
|---|---|
| `status` | `complete` or `partial` |
| `items[].type` | `recommendation`, `summary` or `notice` |
| `items[].label` | Recommendation label, `null` for system items. Clients accept unknown labels |
| `items[].priority` | 1 high, 2 normal, 3 information. Fixed per label, not a model score |
| `items[].category` | `summary`, `precaution`, `outdoor_activity`, `hydration`, `clothing` or `notice` |
| `freshness` | The [freshness object](#freshness-object) |

Items arrive in display order. When no label is selected, a `notice` says that no specific recommendation was produced and that this does not mean conditions are safe.

| Situation | Response |
|---|---|
| Briefing exists | 200 |
| No briefing for a past date (never due, or removed by retention), or a future date | 404 `not_found` |
| Today's briefing missing | Generated on request; failure returns 503 |
| Generation failed (today, or a recorded failure for a past date) | 503 `briefing_unavailable` |
| Weather data expired or missing, so today's cannot be generated | 503 `weather_unavailable` |

### Alerts payload

```json
{ "data": [ { "id": 42, "condition": "rain", "severity": "info", "phase": "prepare",
              "status": "upcoming", "title": "Rain likely later today",
              "message": "Carry an umbrella or raincoat if you go out.",
              "valid_from": "2026-12-26T13:00:00Z", "valid_until": "2026-12-26T17:00:00Z",
              "updated_at": "2026-12-26T06:05:00Z" } ],
  "meta": { "freshness": { "observed_at": "2026-12-26T06:00:00Z", "fetched_at": "2026-12-26T06:05:00Z",
                           "age_minutes": 3, "state": "fresh" } } }
```

An empty list means no alert is current, not that conditions are safe. When `freshness.state` is not `fresh`, the app shows that alerting is paused.

### Push registration request

| Field | Meaning |
|---|---|
| `registration_id` | The FCM identifier the app obtained for this installation |
| `app_version` | App version name and code |
| `notifications_enabled` | Whether the operating system currently allows notifications for the app. Informational, used by the eligibility policy |

## 4. Error format

```json
{ "error": { "code": "validation_failed", "message": "The given data was invalid.",
             "details": { "latitude": ["Latitude must be between -90 and 90."] },
             "request_id": "b1f6c2d0" } }
```

| HTTP | `code` | When |
|---|---|---|
| 400 | `invalid_request` | Malformed JSON or parameters |
| 401 | `unauthenticated` | Missing, invalid, revoked or expired token. The app clears its token |
| 403 | `email_unverified` | The account's email address is not verified |
| 403 | `forbidden` | Action not allowed |
| 404 | `not_found` | Missing resource, or one owned by another user |
| 409 | `location_required` | The endpoint needs a saved location |
| 422 | `validation_failed` | Input failed validation, with `details` per field |
| 422 | `invalid_or_expired_code` | A verification or reset code is wrong, expired, used, replaced or unknown |
| 426 | `app_update_required` | The app version is below the minimum supported version |
| 429 | `rate_limited` | Throttled. A `Retry-After` header is sent |
| 500 | `server_error` | Unexpected failure. Only the `request_id` is returned |
| 503 | `weather_unavailable` | No usable weather data for the request |
| 503 | `briefing_unavailable` | Model inference or another required service failed, so the briefing could not be generated |

## 5. Rate limits

Limits are in the endpoint tables and are ASSUMPTIONS. They are implemented as named limiters. Authentication endpoints are limited per IP and per email. All other endpoints are limited per user. A throttled request returns `429` with `Retry-After`.

## 6. Service dependencies

| Endpoint group | Services called | Data read | Data written |
|---|---|---|---|
| dashboard, weather, environment | WeatherService, ConditionDeriver, BriefingBuilder (read), PreferenceService | Snapshots, briefings, alert states, preferences | none |
| briefings | BriefingBuilder, RecommendationModel | `daily_briefings`, `weather_snapshots` | `daily_briefings` when generated on demand |
| alerts, alert-rules | AlertEvaluator (rule bounds), PreferenceService | `alert_rules`, `alert_states`, `notifications` | `alert_rules` |
| notifications, push-registration | NotificationService | `notifications`, `push_registrations` | Same |
| preferences, me | PreferenceService, PrivacyService, Identity | `users`, `user_preferences` | Same |
| location, places | LocationService | `user_locations` | `user_locations`. Raises `UserLocationChanged` |
| auth, app-config | Identity, AppVersionGate | `users`, `personal_access_tokens` | Tokens |
