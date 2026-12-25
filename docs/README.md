# Climora

**Environmental Intelligence and Personal Safety Platform**

Climora is a location-aware environmental intelligence platform designed to help people make better everyday decisions based on weather and environmental conditions. Rather than simply displaying forecasts, Climora interprets environmental information and turns it into practical recommendations, personalised daily briefings and adaptive safety notifications.

Climora is an **Android application distributed as an APK**, supported by a Laravel backend. It is a software-only system.

## Problem statement

Extreme heat and changing weather conditions present growing challenges to everyday life, particularly in environments where access to reliable electricity and adequate cooling facilities is limited.

In Nigeria, high temperatures, humidity, unreliable electricity and the rising cost of alternative cooling methods can make homes, workplaces and other environments uncomfortable and potentially unsafe.

Although weather information is increasingly accessible through digital applications and meteorological services, knowing the temperature or weather forecast does not necessarily tell individuals how to respond to those conditions.

People may lack timely guidance on suitable clothing, hydration, outdoor activity periods and appropriate precautions.

There is therefore a need for an accessible platform that translates weather information into practical daily guidance and delivers timely, condition-dependent notifications.

Climora addresses this need by combining location-based weather intelligence with adaptive safety recommendations.

## Problems identified

Climora focuses on two connected problems.

### 1. Limited actionable weather information

People can access weather forecasts but may not know how those conditions should influence their daily decisions, including clothing choices, hydration and outdoor activities.

### 2. Lack of timely, condition-dependent reminders

People may forget to take appropriate precautions as conditions change during the day. Fixed reminders do not necessarily reflect actual weather conditions or changing environmental risks.

## Solutions

### 1. Climora Daily Intelligence

Location-based daily weather information and practical recommendations, delivered through the Home and Daily Briefing screens.

- GPS-based weather retrieval.
- Daily weather briefings.
- Weather-based clothing recommendations.
- Hydration guidance.
- Suggestions for suitable outdoor activity periods.
- Rain, UV and cold-weather precautions.

### 2. Climora Smart Alerts

Timely notifications based on changing environmental conditions.

- Adaptive hydration reminders.
- Heat-risk notifications.
- Cooling and shade recommendations.
- Weather-change alerts.
- User-configurable notification thresholds, cooldown and quiet hours.
- Condition-dependent recommendations.

**Design coverage.** The alert engine defines threshold alerts for heat, UV, heavy rain and strong wind. Hydration and shade advice is defined in the Daily Briefing rules (HYD-01, HYD-02). A separate recurring hydration reminder is not yet specified and is listed as an implementation dependency.

## Project objectives

1. Provide users with accessible, location-specific weather information.
2. Translate environmental conditions into practical daily recommendations.
3. Deliver timely notifications based on changing weather conditions.
4. Help users make informed clothing, hydration and outdoor activity decisions.

## Target users

Climora is intended for individuals and organisations that require practical weather and environmental information.

- Students.
- Outdoor workers.
- Market traders.
- Delivery riders.
- Commuters.
- Individuals working in poorly ventilated environments.

## Project scope

- Location-based weather information.
- Environmental recommendation engine.
- Daily weather briefings.
- Adaptive notification system.
- Weather-based clothing and hydration recommendations.

The system uses deterministic, rule-based recommendations. Advanced machine learning, additional communication channels and broader institutional capabilities may be considered in future development.

## Technologies

| Component | Technology |
|---|---|
| Mobile application | Android (Kotlin, Jetpack Compose), distributed as an APK |
| Backend | Laravel (modular monolith) |
| Database | MySQL |
| Weather data | External provider: Open-Meteo |
| Location services | Android location APIs |
| Notifications | Firebase Cloud Messaging with an in-app inbox |

## System architecture

The Android application calls a Laravel API over HTTPS. Scheduled and queued jobs retrieve weather data for each location cell, derive conditions, evaluate rules and send notifications. The application never calls the weather provider directly.

```mermaid
flowchart LR
    U[User] --> A[Android app]
    A -->|HTTPS| B[Laravel backend]
    B --> D[(MySQL)]
    B --> W[Open-Meteo]
    B --> F[Firebase Cloud Messaging]
    F --> A
```

See the [System overview](02-architecture/system-overview.md).

## Repository structure

This documentation set is organised as follows. Source code and documentation share one repository: `android/` (not yet added), `backend/` and `docs/`.

| Path | Purpose |
|---|---|
| [01-product](01-product/README.md) | Problem, product, scope, requirements |
| [02-architecture](02-architecture/README.md) | Structure and decision records |
| [03-technical-specs](03-technical-specs/README.md) | Stack, API, database, authentication, notifications |
| [04-operations](04-operations/README.md) | Configuration and deployment |
| [05-quality](05-quality/README.md) | Testing, security, error handling, audit |
| [06-delivery](06-delivery/README.md) | Phases, workflow, releases |
| [diagrams](diagrams/README.md) | Mermaid diagrams |
| [Document control](DOCUMENT-CONTROL.md) | Approval status, versions, change control |
| [Implementation dependencies](IMPLEMENTATION-DEPENDENCIES.md) | Items to verify or select during implementation |

## Getting started

The backend skeleton is in `backend/`; see [Local setup](../backend/LOCAL_SETUP.md). The Android project has not been added yet. See [Phase 1](06-delivery/implementation-phases.md).

## Environment configuration

See [Environment configuration](04-operations/environment-configuration.md). Credentials and secrets are never committed.

## Contribution guidelines

See [Development workflow](06-delivery/development-workflow.md).

## Status tags

| Tag | Meaning |
|---|---|
| CONFIRMED | Stated in the project brief or by the project |
| DECISION | Approved architectural decision |
| ASSUMPTION | Configurable working value, to be validated |
| FUTURE | Deliberately deferred |
| UNVERIFIED | Technical fact to be verified during implementation |

## Project status

The architecture is **approved**. Climora is in development planning as part of the University of Uyo CSC412 group project. Approval of the architecture does not indicate that the software has been implemented or tested.

## References

Research and guidance on extreme heat, weather information and environmental safety: World Health Organization (WHO), Nigerian Meteorological Agency (NiMet), World Meteorological Organization (WMO), relevant Nigerian public-health and environmental agencies, and official weather API documentation. These bodies are sources for review; this documentation does not claim their endorsement of Climora's thresholds. Technical references are listed in [External services](03-technical-specs/external-services.md).
