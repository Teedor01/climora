# Notification system

Push delivery is best-effort and runs through Firebase Cloud Messaging (FCM). The inbox in the database, not the push, is the record of what happened. Climora never claims guaranteed delivery. Diagrams: [notification delivery flow](../diagrams/09-notification-delivery-flow.md), [alert processing sequence](../diagrams/08-alert-processing-sequence.md).

## 1. Verified facts and open checks

| Fact | Status |
|---|---|
| On Android 13 (API 33) and higher, `POST_NOTIFICATIONS` is a runtime permission and notifications are off by default for new installs. If denied, all of the app's channels are blocked. The user can change it at any time | Verified (Android documentation) |
| An FCM high-priority message is delivered immediately, including to dozing devices, but must result in a user-visible notification or the system may lower the priority of later messages. The app has only a few seconds in the message handler | Verified (Firebase documentation) |
| The time-to-live of an FCM message can be set, and an undelivered message is dropped when it expires | Verified (Firebase documentation) |
| An FCM registration on Android that has been inactive for 270 days expires. Firebase recommends keeping registrations fresh | Verified (Firebase documentation) |
| Firebase documentation describes a newer registration approach based on installation identifiers and an Android message configuration variant for timely user-visible messages. Exact calls and fields to use | UNVERIFIED. To be confirmed in the Phase 1 spike (OD-06) |
| FCM delivery needs Google Play services on the phone | UNVERIFIED in this research. Treated as a requirement until confirmed |
| A force-stopped Android app does not receive FCM messages until the user opens it again | UNVERIFIED in this research. Documented as a risk |
| Some manufacturers restrict background activity beyond standard Android behaviour | UNVERIFIED. Documented as a risk and covered by device testing |

In this documentation the term **push registration** means whatever the current Firebase SDK returns to identify an app installation. It is stored in `push_registrations.registration_id`.

## 2. Registration flow

| Step | Where | Detail |
|---|---|---|
| 1 | Settings | The Enable notifications control explains what will be sent. It appears for every Android version |
| 2 | App | On Android 13 and higher the app requests `POST_NOTIFICATIONS` from the user's tap. Below 13 no prompt exists |
| 3 | App | The app obtains the FCM registration through the Firebase SDK |
| 4 | App to API | `PUT /api/v1/push-registration` with the identifier, app version and whether notifications are currently enabled |
| 5 | API | Upsert by the hash of the identifier, linked to this installation's token |
| 6 | Settings | `push_enabled` is set when the user confirms |

## 3. Registration lifecycle

| Event | Action |
|---|---|
| App launch with notifications allowed | Obtain the current registration. If it differs from the stored one, or the last confirmation is old, send it again. The server records `last_registered_at` |
| Firebase issues a new registration | The messaging service sends it to the API (this is the platform callback for a changed registration) |
| User signs out | The app deletes its push registration on the server, then clears local data |
| Notification permission revoked, or all channels disabled in system settings | Detected on resume. The app reports `notifications_enabled` false. Settings shows the state |
| FCM reports the registration unregistered or invalid | The registration is set inactive, the delivery is marked `invalid_registration`, nothing is retried |
| Registration not confirmed for a long time | A scheduled task deactivates registrations nearing FCM's inactivity expiry. The exact interval follows Firebase guidance (OD-06) |
| Inactive for 30 days | Removed by the prune command |
| Account deleted | All registrations are removed with the account |

## 4. Message format

Messages are **data messages** with high priority. The app builds the visible notification itself (D5), which gives one code path whether the app is in the foreground or the background and lets the app choose the channel from the severity.

| Field | Content |
|---|---|
| `type` | `alert` |
| `notification_id` | Id of the inbox item |
| `severity` | `info`, `warning` or `critical` |
| `title`, `body` | Text already rendered in the user's units. **Never contains the place name** or any personal data |
| `tag` | The replacement tag, so newer advice replaces the earlier notification |
| `phase`, `valid_until` | `prepare` or `act`, and when the message expires |
| `route` | An in-app destination such as `alerts/42`. The app maps it to an internal screen and ignores unknown routes |

| Request setting | Value |
|---|---|
| Priority | High |
| Time-to-live | 2 hours or until `valid_until`, whichever is sooner (ASSUMPTION). The inbox still holds it |
| Android configuration | The exact request fields follow the Firebase documentation confirmed in the spike (OD-06) |
| Size | Small. Identifiers and short text only |

Alert `title` and `body` describe what is happening or expected and what to do, from reviewed templates suited to the delivery time ([Smart Alerts](../02-architecture/smart-alerts.md)). Payloads never carry model outputs.

## 5. Notification channels

Channel identifiers are permanent. Once a channel exists on a phone, only the user can change its importance, so importance values must be decided before the first release (ASSUMPTION, to be reviewed by the UI/UX Designer).

| Channel id | Name shown | Used for | Importance |
|---|---|---|---|
| `alerts_critical` | Critical alerts | Severity `critical` | High |
| `alerts_warning` | Warnings | Severity `warning` | Default |
| `alerts_info` | Advice and preparation | Severity `info` and future briefing notifications | Default |

The app creates the channels at first launch, before any notification is shown.

### Approval pending: notification defaults

Version 3.0 changed two user-facing defaults. No product or UI approval of these specific values is recorded. The app has no notification channels yet, and this must be settled before it creates them, because importance cannot be changed by the app afterwards.

| Change | Before | Now |
|---|---|---|
| Default `min_notify_severity` | `warning` | `info` |
| Importance of channel `alerts_info` | Low | Default |

| Approval | Name | Date | Decision |
|---|---|---|---|
| Product | Pending | Pending | Pending |
| UI/UX | Pending | Pending | Pending |

## 6. Receiving and showing

| Situation | Behaviour |
|---|---|
| App in the background or closed | The messaging service builds the notification on the channel for its severity. Tap opens the app on the Alerts screen |
| App in the foreground | The app refreshes the inbox and shows an in-app banner instead of a heads-up notification |
| Tap | An explicit, internal intent opens the main screen with the `route`. If the user is signed out, the app shows sign-in. Unknown routes open Home |
| Handler time | The handler does no network call. It only builds the notification |
| Unknown message type | Ignored |

## 7. Eligibility policy

`NotificationPolicy` runs after the inbox item exists. The inbox is never skipped. Only the push is decided. Checks run in this order.

| Check | Failing result |
|---|---|
| The message has not expired or been superseded | No push. Reason `expired` |
| User has `push_enabled` | No push. Reason `push_disabled` |
| Alert severity is at or above `min_notify_severity` | No push. Reason `below_min_severity` |
| User has at least one active push registration | No push. Reason `no_registration` |
| The installation reports notifications enabled | No push to that installation. Reason `os_notifications_disabled` |
| Local time is outside quiet hours | Held. Reason `quiet_hours` |

Quiet hours use the effective timezone, which is the location timezone when a location exists. A window that crosses midnight, such as 22:00 to 07:00, counts as inside when the time is at or after the start or before the end. Quiet hours hold pushes for every severity, because an override setting is not in the agreed scope (OD-16). Held alerts are released by `ReleaseHeldNotifications` every 15 minutes: for a notification held for quiet hours that is under 12 hours old, that has not expired or been superseded and whose user is now outside quiet hours, `AlertComposer` re-composes it for the current time and it queues one push and clears the reason. If the alert has cleared, the item stays in history as suppressed. Changing location resets alert states so no alert is evaluated against the old timezone.

## 8. Retries, delivery status and history

| Concern | Decision |
|---|---|
| Queue | `push`, with priority over other queues |
| Retries | Transient FCM errors retry with backoff of 1, 5 and 15 minutes and stop 30 minutes after the notification was created (ASSUMPTION) |
| Invalid registration | No retry. The registration is deactivated |
| History | The `notifications` table and its delivery rows, kept 90 days, independent of push |

| Status | Meaning |
|---|---|
| `pending` | Queued, not yet sent |
| `accepted` | FCM accepted the message. This does not prove the phone displayed it |
| `failed` | Retries ended without acceptance |
| `invalid_registration` | The registration is no longer valid and has been deactivated |
| `skipped` | The registration was removed or inactive before sending |

There is no read receipt from the phone, and the app does not imply one. The unread count and inbox are fetched when the app opens or resumes. There is no periodic polling in the MVP.

## 9. Behaviour in each situation

| Situation | Detection | System response | What the user sees |
|---|---|---|---|
| Permission denied at the prompt (Android 13 and higher) | Permission check | `push_enabled` stays off. Alerts are still created | A banner explaining how to allow notifications. The inbox works |
| Permission revoked later, or a channel disabled | Check on resume | The app reports `notifications_enabled` false. Alerts are still created | Settings shows push as blocked, naming the channel if only one is off |
| Registration invalid | FCM error on send | Registration deactivated, no retry | If no active registration remains, Settings warns that push is not working |
| Phone without Google Play services | Registration cannot be obtained | No push registration exists. Alerts still reach the inbox | Settings states that push is unavailable on this phone (#devices-without-google-play-services) |
| App force-stopped by the user | Not detectable by the server | FCM cannot deliver until the app is opened (UNVERIFIED) | Inbox shows the items on next open |
| Device in Doze or battery saver | n/a | High priority messages are delivered immediately per Firebase documentation | The notification, subject to manufacturer restrictions (UNVERIFIED) |
| Phone offline | Not detectable by the server | FCM holds the message until the time-to-live ends | The notification on reconnection if still valid, and always the inbox |
| FCM temporarily unavailable | 5xx, timeout or 429 on send | Retry with backoff until 30 minutes after creation, then `failed` | The inbox item with a failed-push marker |
| Quiet hours | Policy check | Held and released later if still relevant | The inbox item at once, the push after quiet hours |

The app states that push messages can be delayed or not delivered and that the Alerts screen is the complete record.

### Devices without Google Play services

FCM delivery on Android depends on Google Play services (UNVERIFIED). On phones without it the app cannot receive push. The MVP does not include a fallback. The inbox is current whenever the app is opened. A periodic fetch fallback is a FUTURE option (OD-22). Whether the intended users have Google Play services is an open question (OD-18).

## 10. Security and privacy of the push path

The Firebase service account file lives outside the web root with restrictive permissions, and its path comes from the environment. Push registration identifiers are treated as secrets: they are not logged and are looked up by hash. Payloads carry no coordinates, email address or place name. Only the owner can register or remove a registration, enforced by the token link and policy.
