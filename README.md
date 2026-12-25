# Climora

**Environmental Intelligence and Personal Safety Platform**

Climora is a location-aware environmental intelligence platform designed to help people make better everyday decisions based on weather and environmental conditions.

Rather than simply displaying weather forecasts, Climora interprets environmental information and turns it into practical recommendations, personalised daily briefings and adaptive safety notifications. Through the integration of weather APIs and physical environmental sensors, the platform aims to provide users with both outdoor weather information and indoor environmental monitoring.

---

## Proposed Problem Statement

Extreme heat and changing weather conditions present growing challenges to everyday life, particularly in environments where access to reliable electricity and adequate cooling facilities is limited.

In Nigeria, high temperatures, humidity, unreliable electricity and the rising cost of alternative cooling methods can make homes, workplaces and other environments uncomfortable and potentially unsafe.

Although weather information is increasingly accessible through digital applications and meteorological services, knowing the temperature or weather forecast does not necessarily tell individuals how to respond to those conditions.

People may lack timely guidance on suitable clothing, hydration, outdoor activity periods and appropriate precautions. Furthermore, weather applications generally provide estimated outdoor conditions for a geographical area, which may differ significantly from the actual temperature and humidity inside buildings.

There is therefore a need for an accessible platform that translates weather and environmental information into practical daily guidance, delivers timely condition-dependent notifications and enables users to monitor their immediate indoor environments.

**Climora proposes to address this need by combining location-based weather intelligence, adaptive safety recommendations and physical environmental monitoring in one platform.**

---

## Problems Identified

Climora focuses on three interconnected problems:

### 1. Limited Actionable Weather Information

People can access weather forecasts but may not know how those conditions should influence their daily decisions, including clothing choices, hydration and outdoor activities.

### 2. Lack of Timely, Condition-Dependent Reminders

People may forget to take appropriate precautions as environmental conditions change throughout the day. Fixed reminders do not necessarily reflect the actual weather conditions or changing environmental risks.

### 3. Differences Between Outdoor and Indoor Environmental Conditions

Weather APIs provide estimated outdoor conditions for geographical locations. However, indoor environments such as homes, shops and workplaces may have significantly different temperature and humidity levels.

---

## Proposed Solutions

Climora addresses these problems through three interconnected modules.

### 1. Climora Daily Intelligence

Provides location-based daily weather information and practical recommendations.

Features include:
- GPS-based weather retrieval.
- Daily weather briefings.
- Weather-based clothing recommendations.
- Hydration guidance.
- Suggestions for suitable outdoor activity periods.
- Rain, UV and cold-weather precautions.

### 2. Climora Smart Alerts

Provides timely notifications based on changing environmental conditions.

Features include:
- Adaptive hydration reminders.
- Heat-risk notifications.
- Cooling and shade recommendations.
- Weather-change alerts.
- User-configurable notification frequency and quiet hours.
- Condition-dependent recommendations.

### 3. Climora Environment Monitor

Monitors actual indoor environmental conditions through connected physical sensors.

Features include:
- Temperature and humidity monitoring.
- ESP32-based sensor integration.
- Indoor environmental readings.
- Indoor and outdoor condition comparison.
- Environmental notifications when conditions become excessively hot.

---

## Project Objectives

The objectives of Climora are to:

1. Provide users with accessible, location-specific weather information.
2. Translate environmental conditions into practical daily recommendations.
3. Deliver timely notifications based on changing weather conditions.
4. Help users make informed clothing, hydration and outdoor activity decisions.
5. Enable indoor temperature and humidity monitoring through connected physical sensors.
6. Integrate outdoor weather information and indoor sensor readings into a unified platform.

---

## Target Users

Climora is intended for individuals and organisations that require practical environmental information and monitoring.

Potential users include:
- Students.
- Outdoor workers.
- Market traders.
- Delivery riders.
- Commuters.
- Individuals working in poorly ventilated environments.
- Businesses and workplaces interested in environmental monitoring.

---

## Project Scope

The initial project focuses on developing the core Climora platform, consisting of:

- Location-based weather information.
- Environmental recommendation engine.
- Daily weather briefings.
- Adaptive notification system.
- Weather-based clothing and hydration recommendations.
- Physical temperature and humidity sensor integration.
- Indoor environmental monitoring.

The system will initially use rule-based recommendations supported by established weather and heat-safety guidance.

Advanced machine learning, additional communication channels and broader institutional monitoring capabilities may be considered for future development.

---

## Proposed Technologies

The following technologies are being considered for implementation:

| Component | Proposed Technology |
|---|---|
| Mobile application | [To be specified] |
| Backend | [To be specified] |
| Weather data | Weather API |
| Location services | GPS / Location API |
| Physical controller | ESP32 |
| Temperature and humidity sensor | SHT31 or equivalent |
| Notifications | [To be specified] |
| Database | [To be specified] |

Final technology choices will follow the approved system architecture.


---

## Continuous Integration

GitHub Actions checks the Android app and the Laravel backend separately. Nothing is deployed, and no secrets or production credentials are needed.

| Workflow | Checks |
|---|---|
| Backend CI (`.github/workflows/backend-ci.yml`) | `composer.json` and lockfile validation, dependency install, Laravel Pint, migrations on in-memory SQLite, tests (PHP 8.4) |
| Android CI (`.github/workflows/android-ci.yml`) | Debug unit tests, Android lint, debug APK build (JDK 17) |

The Android project has not been added yet. Until `android/` exists, the Android build job shows as **Skipped** with a warning. Skipped means nothing was verified. After `android/` is added, an incomplete Gradle wrapper fails the check.

### When they run

Each workflow runs on pull requests targeting `main` and on pushes to `main`, only when its own directory (`backend/` or `android/`) or its own workflow file changes.

Because of these path filters, do not mark either workflow as a **required** status check in branch protection. A pull request that does not trigger a required workflow stays blocked waiting for it.

### Reading a failed check

Open the pull request, select **Details** next to the failed check, and expand the first red step.

| Failed step | Likely cause |
|---|---|
| Validate / Install dependencies | `composer.lock` is out of date with `composer.json`, or a PHP version or extension does not match |
| Check code style | Run Pint locally (without `--test`) to fix formatting |
| Check migrations | A migration does not run on SQLite |
| Run tests / Run unit tests | A test failed; the log names it |
| Run Android lint / Build debug APK | Lint errors or compile errors; download `android-reports` from the run summary |

### Running the checks locally

Backend (requires PHP 8.4.1 or newer with `pdo_sqlite`, and Composer). Windows `cmd.exe`:

```bat
cd backend
composer validate --strict --no-check-publish
composer install
if not exist .env copy .env.example .env
rem Only for a new .env without an APP_KEY:
php artisan key:generate
vendor\bin\pint --test
composer test
```

On macOS or Linux, use `cp` instead of `copy`, and `vendor/bin/pint --test`.

To check migrations without touching your MySQL database:

```bat
set "DB_CONNECTION=sqlite"
set "DB_DATABASE=:memory:"
php artisan migrate
set "DB_CONNECTION="
set "DB_DATABASE="
```

Android (once `android/` exists, with JDK 17 and the Android SDK):

```bat
cd android
gradlew.bat testDebugUnitTest lintDebug assembleDebug
```

On macOS or Linux, use `./gradlew`.
