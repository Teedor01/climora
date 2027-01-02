# Error handling and reliability

This document defines how the system behaves when parts fail. Component-level failure behaviour is in [System architecture](../02-architecture/system-architecture.md#component-catalogue). Operational recovery is in [Operational requirements](../04-operations/operational-requirements.md#monitoring-and-recovery).

## 1. Failure scenarios

| Scenario | Detection | System response | User sees | Logging | Recovery and retry |
|---|---|---|---|---|---|
| Weather provider unavailable | Adapter raises `ProviderUnavailable` | Last snapshot stays in use. The job retries 3 times. The cell is skipped for 30 minutes after exhaustion | A stale badge after 90 minutes, then the expired state after 6 hours | Warning per failed attempt, error when exhausted | Next scheduled cycle. Retries are automatic |
| Database unavailable | Connection errors | API returns an error. Error handling never queries the database. Jobs fail fast and keep their place | An error state with retry. Cached data if it exists | Error in the file log, not the database | Restore service. Jobs resume by themselves |
| Queue worker stopped | Heartbeat or backlog check | Work waits in the queue. Pushes older than 30 minutes are dropped when finally due | Stale data badges and delayed alerts | Error from `queue:monitor` | Restart the worker. Automatic catch-up |
| FCM unavailable | 5xx, timeout or 429 on send | Retry with backoff until 30 minutes after creation, then mark `failed` | The inbox item with a failed-push marker | Warning in the `integrations` channel | Automatic within the window only |
| Invalid environmental data | Validation fails | Reject the snapshot, or null the field | The previous data with its age | Warning with field and reason, never the whole payload | The next cycle fetches again. No retry of the same payload |
| Recommendation model unavailable, erroring or incomplete | Error or invalid output from the model interface | No briefing; `failed` record; `503 briefing_unavailable`; job retries. No rule fallback. Alerts continue | Briefing could not be generated, with retry | Error log | Job retry policy, then on request |
| Language layer unavailable (if adopted) | Timeout or error | Template text used | Normal briefing | Warning | None needed |
| User location unavailable | No `user_locations` row, or the phone reports an error | Location-dependent screens show the empty state. No jobs run for the user | A prompt to set a location | None for an expected state | The user sets a location |
| Network interruption on the phone | The request fails or the phone is offline | The app shows cached data with its age and an offline marker | The offline marker, a retry control | None | The user retries. The app refreshes when the network returns and the app is resumed |
| Token expired or revoked | `401 unauthenticated` | The app clears token and cache and shows sign-in | The sign-in screen. Unsaved form input may be lost, and forms warn about this | Info in the `security` channel | Sign in again |
| Notification permission denied | Permission check on the phone | No push is shown. Alerts continue to the inbox | A banner explaining how to allow notifications | None | The user changes the setting |
| Phone without Google Play services | Registration cannot be obtained | No push. Alerts continue to the inbox | A note that push is unavailable on this phone | None | None in the MVP (OD-22) |
| Stale weather data | Snapshot age above 90 minutes | Responses carry the stale state. Briefings add a notice. New alerts paused | Amber badge and "alerts paused", never an all-clear | Count of stale cells in the daily log summary | As for provider outage |
| Unsupported app version | `X-App-Version` below the minimum | `426 app_update_required` | A blocking update screen | Counter only | The user installs the new APK |
| Email provider failure | Mail job fails | Retries 3 times. The failure is visible in `failed_jobs` | A resend control, throttled | Warning | Resend. Fix the provider |
| Wrong or expired account code | Code check fails | None | Same message for every cause, with an option to request a new code | Info | Request a new code |

## 2. Timeouts, retries and fallbacks

| Operation | Timeout | Retries | Backoff | Fallback |
|---|---|---|---|---|
| App to API call | 3 s connect, 10 s total | One automatic retry for `GET`. Others manual | n/a | Cached data stays on screen |
| Weather provider request | 3 s connect, 10 s total | 3, by the job | 1, 5, 15 min | Last snapshot |
| FCM send | 10 s | Until 30 minutes after creation | 1, 5, 15 min | Inbox item |
| Location request on the phone | 10 s (ASSUMPTION) | Manual | n/a | Manual place selection |
| Queue jobs | Per job policy | Per job policy | Per job policy | `failed_jobs`, reviewed by the team |

## 3. Idempotency

| Operation | Mechanism |
|---|---|
| Weather snapshot store | Unique cell and observation time |
| Alert notification | Unique dedupe key per user and episode, locked state transitions |
| Briefing generation | Unique user and local date |
| Push delivery | Unique notification and registration, skips when already accepted |
| Push registration | Upsert by registration hash and one per token |
| Account deletion | Deleting missing rows is harmless |

## 4. Limits of this design

The backend runs on one server with one database, which is a single point of failure for everything, including cache and queue. Recovery from a total failure is a restore from backup, measured in hours. This is acceptable for the project scope and no uptime guarantee is made. The [scaling path](../04-operations/operational-requirements.md#scaling-path) describes how the single point is removed when usage justifies it.

Push delivery depends on Google Play services, the phone's power and background settings, and the manufacturer. The app therefore never treats push as the only way an alert can be seen.
