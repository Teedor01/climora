# Objectives and scope

## Objectives

1. Provide users with accessible, location-specific weather information.
2. Translate environmental conditions into practical daily recommendations.
3. Deliver proactive, actionable notifications that help users prepare for and respond to weather conditions.
4. Help users make informed clothing, hydration and outdoor activity decisions.

## Target users

- Students.
- Outdoor workers.
- Market traders.
- Delivery riders.
- Commuters.
- Individuals working in poorly ventilated environments.

## Engineering design targets

These targets are validated by tests.

| ID | Objective |
|---|---|
| O1 | Weather provider calls depend on the number of active location cells and the refresh schedule, not on how often users open the app |
| O2 | A user never receives two notifications for the same alert episode within its cooldown |
| O3 | Every user-owned record is reachable only by its owner, enforced by policies and tested |
| O4 | The app remains usable with last-known data and a visible age indicator when the provider or the network is unavailable |
| O5 | Alert delivery does not depend on the app being open, and the notification inbox remains the complete record when push fails |

## In scope

| Area | Scope |
|---|---|
| Client | Native Android app distributed as a signed APK (see [Architecture decisions](../02-architecture/architecture-decisions.md), ADR-03 and ADR-12) |
| Modules | Home Dashboard, Daily Briefing, Smart Alerts, My Environment, Settings, and sign-in |
| Backend | Laravel API, scheduler, queue workers and MySQL database |
| Data | Weather and optional air-quality data from an external provider |
| Intelligence | Model-based briefing recommendations; proactive threshold and forecast based alerts |
| Notifications | Android push through Firebase Cloud Messaging, with an in-app inbox |
| Account | Registration, email verification, sign-in, password reset, data export and deletion |
| Delivery | Testing, deployment, release process and documentation |

## Out of scope

| Item | Note |
|---|---|
| Web or browser client | The client is Android only |
| iOS and other platforms | Not planned |
| Family safety feature, classroom monitoring | Excluded from the agreed project scope |

## Deferred

| Item | Note |
|---|---|
| Optional language-model layer that explains model predictions, and a possible conversational feature | FUTURE. Never decides risk or overrides predictions |
| Physical sensors and indoor environment monitoring | Deferred. Not part of the software-only MVP |
| Paid or additional weather providers | Only if the free tier or terms stop being suitable |
| Redis for cache, queue and sessions, and a multi-server deployment | Only when measured triggers are met (see [Operational requirements](../04-operations/operational-requirements.md)) |
| Google Play distribution | Distribution channel is an implementation decision |
| Intraday briefing refresh, travel-aware location reminders | FUTURE |

## Constraints

| Constraint | Source |
|---|---|
| Laravel 13 on PHP | Approved architecture (ADR-02) |
| Open-Meteo, under its non-commercial free-tier licence | Approved architecture (ADR-10) |
| The simplest architecture that meets the requirements is preferred. No microservices, no unnecessary abstraction | Architectural principle |
| Recommendations come primarily from a trained ML model, not manually coded weather rules | [ADR-14](../02-architecture/architecture-decisions.md#adr-14-trained-machine-learning-model-for-recommendations) |
