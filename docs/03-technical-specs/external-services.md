# External services

Each external dependency, what Climora uses it for, its known terms and limits, and what has and has not been verified. Integration design is in [Integrations](../02-architecture/integrations.md).

## 1. Service catalogue

| Service | Used for | Known terms and limits | Status |
|---|---|---|---|
| Open-Meteo Forecast API | Weather per cell | Free tier for non-commercial use, no key. Fewer than 10,000 calls per day, 5,000 per hour, 600 per minute, 300,000 per month. CC BY 4.0 attribution required. Commercial use needs a paid plan | Verified. Accuracy for Nigeria and any service level UNVERIFIED |
| Open-Meteo Air Quality API | Optional modelled air quality | Global data is CAMS model output at about 0.4 degrees (roughly 45 km), 3-hourly, forecasts to 5 days. A finer European dataset does not cover Nigeria | Verified |
| Firebase Cloud Messaging | Push delivery | Needs a Firebase project and a service account for sending. Android registrations expire after 270 days of inactivity. Quotas not verified | Partly verified (see [Notification system](notification-system.md#1-verified-facts-and-open-checks)) |
| Google Play services | FCM delivery and optional location service on the phone | Required on the phone for FCM (UNVERIFIED) | To be selected (OD-18) |
| Email provider | Verification and reset email | Not selected | To be selected (OD-03) |
| Hosting provider | Backend VPS | Not selected. Needs PHP, MySQL, cron and persistent workers | To be selected (OD-01) |
| Backup storage | Encrypted database dumps | Off-server storage. Not selected | Open |
| APK distribution channel | Delivering the app to phones | Not selected | To be selected (OD-19) |
| Places source | Manual location search | Bundled list or geocoder | To be selected (OD-04) |
| Uptime monitor | Polling `/health` | Free options, limits UNVERIFIED | To be selected (OD-15) |

## 2. Weather provider comparison

Open-Meteo rows come from its own site. Other rows come from a competitor's blog post and are **secondary and UNVERIFIED**. No provider was verified for forecast accuracy in Nigeria.

| Provider | Free tier as sourced | Commercial use | Nigeria suitability | Verdict |
|---|---|---|---|---|
| Open-Meteo | No key. Under 10,000 calls per day. 16 day forecast. CC BY 4.0 | Free tier non-commercial. Paid plans allow it | Global model data. Station-level accuracy UNVERIFIED | Selected |
| OpenWeatherMap One Call | About 1,000 calls per day | Reported allowed | UNVERIFIED | Fallback candidate |
| WeatherAPI.com | About 100,000 calls per month | Reported allowed | UNVERIFIED | Fallback candidate |
| Visual Crossing | About 1,000 records per day | Reported allowed | UNVERIFIED | Not needed |
| Weatherstack | 100 calls per month | Non-commercial only | UNVERIFIED | Rejected, quota too small |
| US National Weather Service | No key | Public domain | US locations only | Rejected, no Nigerian coverage |

Dependency statement: Climora depends on Open-Meteo's availability and terms. If the project is ever monetised, the free tier no longer applies and a paid plan or another provider is required. The adapter interface makes that change local.

## 3. Firebase configuration

| Item | Note |
|---|---|
| Projects | A separate Firebase project for staging and production, so test pushes never reach production users |
| App configuration file | The Android app embeds a Firebase configuration that identifies the project. It is not a send credential. It is kept out of public repositories and injected per build variant |
| Server credential | A service account file used only by the backend, outside the web root, limited to sending messages |
| Quotas | Not verified |

## 4. References

All sources were accessed on 21 December 2026 through the search tool unless noted. A reference marked secondary is not an authoritative source and supports a claim only where the text says so. Items marked not re-fetched are cited from earlier research in this project.

| # | Source | Address | Used for | Type |
|---|---|---|---|---|
| 1 | Laravel release notes and support policy | https://laravel.com/docs/releases | Laravel 13, PHP range, support dates, starter kit status | Primary, not re-fetched |
| 2 | Laravel 13 queues | https://laravel.com/docs/13.x/queues | Queue behaviour and retries | Primary |
| 3 | Laravel Sanctum | https://laravel.com/docs/13.x/sanctum | Mobile tokens, hashing, expiry | Primary |
| 4 | Laravel 13 deployment | https://laravel.com/php/docs/13.x/deployment | Server requirements, optimisation, restarts, health route | Primary |
| 5 | Laravel task scheduling (older versions) | https://laravel.com/docs/6.x/scheduling | Cron entry, overlap protection | Primary, older version |
| 6 | Laravel Cloud scheduled tasks | https://laravel.com/cloud/docs/scheduled-tasks | Scheduler on a managed platform | Primary |
| 7 | Laravel News, scheduler on multiple servers | https://laravel-news.com/laravel-scheduler-multiple-servers | One-server lock on the cache | Secondary |
| 8 | Sevalla Laravel queue guide | https://docs.sevalla.com/guides/php/laravel/queues.md | Default queue connection in Laravel 13 | Secondary |
| 9 | Android: notification runtime permission | https://developer.android.com/develop/ui/views/notifications/notification-permission | POST_NOTIFICATIONS behaviour | Primary |
| 10 | Android: request location permissions | https://developer.android.com/training/location/permissions | Approximate location | Primary |
| 11 | Android: request location access at runtime | https://developer.android.com/develop/sensors-and-location/location/permissions/runtime | Runtime location flow | Primary |
| 12 | AndroidX security-crypto package summary | https://developer.android.com/reference/kotlin/androidx/security/crypto/package-summary | Deprecation of the library | Primary |
| 13 | ProAndroidDev, migration away from EncryptedSharedPreferences | https://proandroiddev.com/goodbye-encryptedsharedpreferences-a-2026-migration-guide-4b819b4a537a | Keystore-based replacement | Secondary |
| 14 | Firebase: Android message priority | https://firebase.google.com/docs/cloud-messaging/android-message-priority | High priority behaviour | Primary |
| 15 | Firebase: registration token management | https://firebase.google.com/docs/cloud-messaging/manage-tokens | 270 day expiry, registration freshness | Primary |
| 16 | Firebase: about FCM messages | https://firebase.google.com/docs/cloud-messaging/concept-options | Message types | Primary |
| 17 | Firebase: setting message lifespan | https://firebase.google.com/docs/cloud-messaging/customize-messages/setting-message-lifespan | Time-to-live | Primary |
| 18 | Open-Meteo terms | https://open-meteo.com/en/terms | Free tier limits, non-commercial use, CC BY 4.0 | Primary |
| 19 | Open-Meteo air quality API | https://open-meteo.com/en/docs/air-quality-api | CAMS global resolution and variables | Primary |
| 20 | Weatherstack blog comparing weather APIs | https://blog.weatherstack.com/?p=15611 | Other providers' free tiers | Secondary, competitor source |
| 21 | NDPC, GAID 2025 | https://ndpc.gov.ng/wp-content/uploads/2025/07/NDP-ACT-GAID-2025-MARCH-20TH.pdf | Directive text | Primary |
| 22 | DLA Piper, Data Protection in Nigeria | https://www.dlapiperdataprotection.com/?c=NG | Act and Directive dates, summary | Secondary |
| 23 | KPMG, review of the GAID 2025 | https://assets.kpmg.com/content/dam/kpmg/ng/pdf/2025/05/Review%20of%20the%20NDPA%20General%20Application%20and%20Implementation%20Directive%20GAID%202025.pdf | Consent and obligations summary | Secondary |
| 24 | Future of Privacy Forum, Nigeria's Data Protection Act | https://fpf.org/blog/nigerias-new-data-protection-act-explained/ | Act overview | Secondary |
| 25 | OWASP Top 10:2025 | https://owasp.org/Top10/2025/0x00_2025-Introduction/ | Backend security test checklist | Primary |
| 26 | Vercel, Laravel and PHP with Docker | https://vercel.com/kb/guide/laravel-php-with-docker | Why Vercel does not suit persistent workers | Primary |
