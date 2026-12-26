# Product overview

## Description

Climora is a location-aware environmental intelligence platform designed to help people make better everyday decisions based on weather and environmental conditions. Rather than simply displaying forecasts, Climora interprets environmental information and turns it into practical recommendations, personalised daily briefings and adaptive safety notifications.

It is delivered as an application for **Android phones, distributed as an APK**. Recommendations are generated on the backend primarily by a trained machine learning model ([Recommendation model](../02-architecture/recommendation-model.md)). Alerts use thresholds and forecast conditions. The system is software-only.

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

Proactive notifications that help users prepare for the day and respond as conditions change.

- Preparation advice from the forecast, for example clothing, water or an umbrella.
- Advice during the day when heat, UV, humidity, rain or strong wind arrives.
- Guidance suited to the time of delivery.
- User-configurable thresholds, cooldown, severity and quiet hours.

**Design coverage.** See [Smart Alerts](../02-architecture/smart-alerts.md). Alerts are separate from the [recommendation model](../02-architecture/recommendation-model.md) used by the Daily Briefing. A separate fixed-interval hydration reminder is not specified and is listed as an implementation dependency.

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

The Android app calls a Laravel backend over HTTPS. The backend refreshes weather data from Open-Meteo in the background, generates briefings with the recommendation model, evaluates current and forecast alert conditions, stores results in MySQL, and sends push messages through Firebase Cloud Messaging. See [System overview](../02-architecture/system-overview.md) for the architecture.
