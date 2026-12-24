# Product overview

## Description

Climora is a location-aware environmental intelligence platform designed to help people make better everyday decisions based on weather and environmental conditions. Rather than simply displaying forecasts, Climora interprets environmental information and turns it into practical recommendations, personalised daily briefings and adaptive safety notifications.

It is delivered as an application for **Android phones, distributed as an APK**. Recommendations and alerts are produced by deterministic rules on the backend. The system is software-only.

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

## Application areas

| Area | Solution | Purpose | Screens |
|---|---|---|---|
| Home Dashboard | Daily Intelligence | Current conditions, indicators, top briefing items, active alerts, data age | Home |
| Daily Briefing | Daily Intelligence | Prioritised recommendations | Briefing |
| My Environment | Daily Intelligence | Outdoor conditions and optional air-quality estimate | My Environment |
| Smart Alerts | Smart Alerts | Alerts, rules, history, delivery status | Alerts, inbox |
| Settings | Both | Account, location, notification and privacy controls | Settings |

Sign-in (registration, email verification, password reset) precedes these areas.

## How the pieces fit

The Android app calls a Laravel backend over HTTPS. The backend refreshes weather data from Open-Meteo in the background, evaluates briefing and alert rules, stores results in MySQL, and sends push messages through Firebase Cloud Messaging. See [System overview](../02-architecture/system-overview.md) for the architecture.
