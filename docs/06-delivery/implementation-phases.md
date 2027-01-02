# Implementation phases

The plan gives the order of work and the dependencies. It gives no calendar dates, because team availability and the course deadline are not known (OD-14). After Phase 1 the Project Lead sizes each phase against real capacity.

## Phase 1: Architecture and technical foundation
| Item | Detail |
|---|---|
| Objectives | Verify the technical dependencies of the approved architecture, set up both project skeletons |
| Deliverables | Spike report covering: Firebase on Android (registration, data message handling, high priority delivery, registration refresh), token authentication with Sanctum, package compatibility with Laravel 13, a real Open-Meteo call for several Nigerian cells, device coverage and Google Play services for the intended users, the places source, model serving options (OD-29). Laravel 13 skeleton and Android project skeleton in the single repository, CI for both, staging server with `/health`. Design system started. Decisions on hosting, domain, email and distribution |
| Dependencies | None |
| Responsible roles | System Architect (lead), Backend Developer, Android Developer, UI/UX Designer, DevOps Engineer, Business Analyst, Project Lead |
| Completion | Every implementation decision that blocks Phase 2 is decided. Spike report confirms or changes the affected documents. Both skeletons build in CI, and the backend runs on staging |
| Major risks | The push design does not work as documented. Hosting, domain or email unfunded. Package incompatibility with Laravel 13. Intended users lack Google Play services |

## Phase 2: Authentication and core application structure

| Item | Detail |
|---|---|
| Objectives | Sign-in end to end, with the user-isolation test harness in place from the start |
| Current status | **Backend authentication slice implemented in source (1 January 2027):** registration, queued signed email verification and resend, sign-in/sign-out, forgot/reset/change password, Sanctum tokens with the configured 90-day default (OD-16 assumption), required app-version header, app configuration, request-ID correlation, security-event logging and documented warning/critical default alert rules. A non-destructive existing-user alert-rule backfill migration and feature tests have been added but have not yet been executed in the developer's environment. This is not Phase 2 completion: production email delivery, Android integration, location schema, policies and endpoint isolation, account deletion/export, the remaining API modules, backup/restore verification and staging acceptance remain outstanding. **OD-20 was approved on 1 January 2027:** the link-based verification and reset must be replaced with codes, and the password minimum lowered from 10 to 8. |
| Deliverables | Backend: registration, verification, sign-in, sign-out, reset, token expiry, app-version gate, `app-config`. Migrations for users, preferences, locations. Default alert rules at registration. Policies and isolation test helper. Android: navigation shell, theme, API client, Keystore token store, sign-in screens, version check. Backup script and one restore test |
| Dependencies | Phase 1 |
| Responsible roles | Backend Developer, Android Developer, QA Engineer, DevOps Engineer |
| Completion | A user can register, verify, sign in, sign out and reset a password on a real phone against staging. TC-23 to TC-27, TC-34, TC-35 and TC-37 pass for the endpoints that exist. A restore into staging has succeeded |
| Major risks | Production email provider not selected (OD-03). Default alert values remain assumptions; info and humidity triggers remain open (OD-36). Android/staging end-to-end verification remains outstanding. |

## Phase 3: Android modules

| Item | Detail |
|---|---|
| Objectives | All five modules built in the app against the agreed API contract and fixture data |
| Deliverables | Screens for Home, Briefing, Alerts, My Environment and Settings with every loading, empty, stale, offline and error state. Last-response cache. Accessibility pass |
| Dependencies | Phase 1 (design, contract fixtures), Phase 2 (shell) |
| Responsible roles | Android Developer, UI/UX Designer |
| Completion | Screens match the design on small and large phones. Offline behaviour works. TC-32 passes |
| Major risks | Contract changes late in the project. Designs not ready |

## Phase 4: Backend services and database integration

| Item | Detail |
|---|---|
| Objectives | Every endpoint in the API specification implemented on real tables |
| Deliverables | Remaining migrations. Services, Form Requests, policies, controllers. Inbox and push registration endpoints. Settings services. Preference and rule bounds. A placeholder weather source for development |
| Dependencies | Phase 2. Phase 1 contract |
| Responsible roles | Backend Developer |
| Completion | Feature tests for every endpoint pass, including isolation tests. The app works against real endpoints with seeded data |
| Major risks | Backend later than the app. Schema changes after screens are built |

## Phase 5: Weather and environmental integrations

| Item | Detail |
|---|---|
| Objectives | Real weather flowing into snapshots on schedule |
| Deliverables | `OpenMeteoClient`, air-quality adapter, `WeatherService`, `ConditionDeriver`, validation, freshness logic, scheduler tasks and weather jobs, daily call cap, places source, attribution line. Data checks on Nigerian cells |
| Dependencies | Phase 4 (tables and services), Phase 1 spike |
| Responsible roles | Backend Developer, Data Analyst |
| Completion | Snapshots refresh hourly on staging for a test set of cells. TC-01 to TC-04, TC-28 and TC-29 pass. A provider outage drill leaves the app in stale and then expired states as designed |
| Major risks | Provider terms or accuracy unsuitable for Nigerian locations. Quota surprises |

## Phase 6: Daily briefing and recommendation engine

| Item | Detail |
|---|---|
| Objectives | Briefings from stored snapshots using an evaluated model ([Recommendation model](../02-architecture/recommendation-model.md)) |
| Deliverables | The [data and ML deliverables](data-and-ml-responsibilities.md), trained model and evaluation report, serving, `BriefingBuilder`, generation task and on-demand fallback, missing-data handling, Briefing screen connected |
| Dependencies | OD-26 to OD-33 and OD-35. Data research and labelling must start well before this phase |
| Responsible roles | Backend Developer, AI/ML Engineer, Data Analyst |
| Completion | TC-05 to TC-08 and TC-39 to TC-44 pass. Agreed acceptance criteria met on the test set |
| Major risks | Suitable data or labels unavailable. Model only reproduces labelling thresholds. Missed precautions. Schedule |

## Phase 7: Smart alerts and push notifications

| Item | Detail |
|---|---|
| Objectives | Proactive, time-aware, actionable alerts that deduplicate, respect preferences and reach phones ([Smart Alerts](../02-architecture/smart-alerts.md)) |
| Deliverables | Current and forecast evaluation, `AlertComposer`, reviewed advice templates, supersede handling, alert evaluation job, state machine, policy, inbox writes, `FcmSender`, push job, held-notification release, stale episode expiry. Android: permission flow, registration lifecycle, messaging service, channels, notification builder, tap handling, inbox |
| Dependencies | Phase 5 (snapshots and derived conditions), OD-36 to OD-40, Phase 2 (identity), Phase 4 (inbox) |
| Responsible roles | Backend Developer, Android Developer |
| Completion | TC-09 to TC-22, TC-33, TC-34, TC-38 and TC-45 to TC-50 pass. A 24 hour simulation shows no duplicate or cooldown violation. Push received on the device matrix |
| Major risks | Manufacturer background restrictions. FCM setup and quotas. Thresholds or advice seen as wrong by users. Too many notifications |

## Phase 8: Testing, hardening and release

| Item | Detail |
|---|---|
| Objectives | A verified, documented release of the backend and the APK |
| Deliverables | Full regression run. Security checklists and scans. Load test at pilot size. Backup and restore drill. Production server, TLS, monitoring. Release build, signing, checksum, distribution. Privacy notice, user guide and technical documentation. Traceability matrix updated |
| Dependencies | Phases 1 to 7 |
| Responsible roles | QA Engineer, Security Engineer, DevOps Engineer, Android Developer, Business Analyst |
| Completion | Every acceptance criterion in the [Testing strategy](../05-quality/testing-strategy.md#7-acceptance-criteria-by-module) is met. The release checklist passes. Release approved by the QA Engineer and the Project Lead |
| Major risks | Late defects. Hosting or email problems found late. Privacy review unfinished. Signing key custody unresolved |

## Order and parallel work

| Can run at the same time | Condition |
|---|---|
| Phase 3 and Phase 4 | After Phase 2, with contract fixtures from Phase 1 |
| Phase 5 and Phase 3 | After Phase 4 services exist |
| Data, labelling and model work for Phase 6 | Starts before Phase 6, alongside real data integration. Synthetic scenarios are for tests only |
| Documentation, privacy notice, test planning | Throughout |

| Must be sequential | Reason |
|---|---|
| Phase 1 before everything | Decisions and spike results change later work |
| Phase 5 before the real-data parts of Phases 6 and 7 | They need real snapshots |
| Phase 5 conditions before Phase 7 alert metrics | Alerts use the derived conditions, not model output |
| Phase 8 after Phases 5 to 7 | Testing and release need the finished features |

The application critical path is Phase 1, Phase 2, Phase 4, Phase 5, Phase 7 and Phase 8. Release also needs Phase 6, whose data and labelling work may be the longest item.

## Project risks and mitigations

Likelihood (L) and impact (I) are judgements, rated Low, Medium or High, and should be reviewed by the team.

| ID | Risk | L | I | Mitigation | Owner role |
|---|---|---|---|---|---|
| R1 | The Android push design does not work as documented (registration flow, message handling, delivery behaviour) | M | H | Phase 1 spike. The inbox is the complete record | Android Developer, Backend Developer |
| R2 | Open-Meteo terms or accuracy are unsuitable for Nigerian locations, or the project becomes commercial | M | H | Data check in Phase 1 and Phase 5. Adapter interface. Revisit conditions in ADR-10 | Data Analyst |
| R3 | Hosting, domain, email or APK distribution is not funded or chosen | H | H | Decide in Phase 1. The cheapest viable backend option is one VPS (ADR-11) | Project Lead |
| R4 | A package is incompatible with Laravel 13 | M | M | Spike. Fall back to direct HTTP calls and framework primitives | System Architect |
| R5 | Recommendations or alerts are wrong or alarming | M | H | Per-label evaluation, expert review, safeguards, disclaimer, user-adjustable alert bounds | Data Analyst, AI/ML Engineer |
| R6 | Scope creep, for example new alert types or new platforms | H | M | Change control. Requirements frozen per phase | Project Lead |
| R7 | Team capacity and double roles slow delivery | H | M | Single accountable role per component. Resize the plan after Phase 1 | Project Lead |
| R8 | Nigerian privacy obligations are misread | M | H | Data minimisation by design. Counsel or supervisor review before launch (OD-11) | Business Analyst, Project Lead |
| R9 | Server failure or data loss | M | H | Encrypted off-server backups, restore drills, documented recovery | DevOps Engineer |
| R10 | Scheduler or worker silently stops | M | M | Heartbeats, `/health`, uptime monitor, deployment checks | Backend Developer |
| R11 | Access control defect exposes another user's data | M | H | Scoped queries, policies, isolation tests on every endpoint | QA Engineer, Security Engineer |
| R12 | Weather provider outage | M | M | Stale and expired handling, retries, no new alerts on old data | Backend Developer |
| R13 | Duplicate or excessive notifications | M | M | State machine, dedupe keys, cooldown tests, 24 hour simulation | Backend Developer |
| R14 | The app and backend drift from the API contract | M | M | Contract fixtures and a regular integration check | Backend Developer, Android Developer |
| R15 | A compromised dependency or a leaked secret | L | H | Audits, lock files, secret scanning, rotation procedure | DevOps Engineer, Security Engineer |
| R16 | The course deadline is earlier than the plan allows | H | M | Size phases after Phase 1. Cut optional items first: air quality, held-alert release | Project Lead |
| R17 | Account email delivery fails | M | M | Queued mail with retries, throttled resend, failure visible in `failed_jobs` | Backend Developer |
| R18 | Manufacturer background restrictions or missing Google Play services prevent push on some phones | M | H | Device matrix testing, inbox as the record, clear Settings messaging, optional fallback later (OD-22). Prevalence for the intended users is UNVERIFIED | Android Developer, QA Engineer |
| R19 | Sideloaded APK friction, platform warnings, or a tampered APK in circulation | M | M | Checksum, single signing key, clear installation guide, distribution channel decision (ADR-13) | DevOps Engineer, Project Lead |
| R20 | Loss or compromise of the release signing key | L | H | Offline custody, two custodians, documented backup and rotation plan (OD-21) | DevOps Engineer, Project Lead |
