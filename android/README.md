# Climora Android app

The Android client for Climora, a location-aware environmental intelligence app (CSC412). This directory holds the **project foundation**: an application shell, navigation, build variants and the basic client plumbing. No product features are implemented.

Architecture: [`docs/02-architecture/application-architecture.md`](../docs/02-architecture/application-architecture.md).

## Verification status

The foundation was written in an environment with no Android SDK and no access to Google Maven or Maven Central.

| Check | Status |
|---|---|
| Unit tests for `Freshness` and `SessionRepository` (compiled with `kotlinc`) | 5 of 5 passed |
| Version catalog read by Gradle 9.6.1 | Passed |
| Dependency resolution, debug, staging and release builds, lint | **Not run** |
| Interceptor and view model unit tests, Compose UI tests | **Not run** |
| Launch on an emulator or device | **Not done** |

Remove this section once CI and a device run have passed.

## Technology stack

| Component | Version |
|---|---|
| Gradle (wrapper) | 9.6.1 |
| Android Gradle plugin (built-in Kotlin) | 9.4.0 |
| Kotlin | 2.4.10 |
| Jetpack Compose BOM, Material 3 | 2026.09.00 |
| Navigation Compose | 2.10.2 |
| Lifecycle (view model, runtime compose) | 2.11.0 |
| Coroutines / serialization | 1.11.0 |
| OkHttp / Retrofit | 5.3.2 / 3.0.0 |
| Firebase BoM (Cloud Messaging only) | 35.3.0 |

All versions are in `gradle/libs.versions.toml`. Compose 1.13 (BOM 2026.11.x and later) needs compileSdk 37.1, so the 1.12 line is used for now.

## Prerequisites

- Android Studio Quail 4 (2026.1.4) or later, needed for AGP 9.4
- JDK 17 or later (CI uses 17; Android Studio's bundled JDK works)
- Android SDK Platform 37 and Build Tools 36.0.0 or later
- Internet access on the first build

## Open and sync

1. In Android Studio choose **Open** and select the `android/` directory, not the repository root.
2. Let Gradle sync start by itself, or use **File > Sync Project with Gradle Files**.
3. Android Studio writes `local.properties` with your SDK path. It is ignored by Git.

On the command line, set `ANDROID_HOME` to your SDK directory.

## Build, run and test

Windows `cmd.exe`, from `android\` (on macOS or Linux use `./gradlew`):

```bat
gradlew.bat assembleDebug
gradlew.bat installDebug
gradlew.bat testDebugUnitTest
gradlew.bat lintDebug
gradlew.bat connectedDebugAndroidTest
gradlew.bat assembleStaging assembleRelease
```

`installDebug` and `connectedDebugAndroidTest` need a running emulator or a connected device. You can also press **Run** in Android Studio.

## Package and layout

Application ID and namespace: `com.climora.app`.

```text
app/src/main/java/com/climora/app/
  config/            per-variant values
  data/api/          OkHttp and Retrofit setup, request headers
  data/security/     Keystore-backed token store
  data/repository/   session repository
  domain/            freshness calculation
  push/              messaging service stub
  ui/                home, briefing, alerts, environment, settings, auth,
                     components, navigation, theme
```

`data/cache/`, `location/` and `ui/update/` from the architecture will be added with the features that need them.

The app starts on Home, because there is no account backend to gate on. Sign-in and registration are reached from Settings.

## Build variants

| Variant | Application ID | Shrunk | Signing |
|---|---|---|---|
| `debug` | `com.climora.app.debug` | No | Local debug key |
| `staging` | `com.climora.app.staging` | Yes | Local debug key, for testing |
| `release` | `com.climora.app` | Yes | Unsigned |

`assembleRelease` needs no credentials and produces an unsigned APK, which cannot be installed until it is signed. Release signing is not configured (OD-21). Keep the release key outside the repository.

### API base URLs

`gradle.properties` holds placeholder `.invalid` URLs that never resolve. Override them per build:

```bat
gradlew.bat assembleStaging -Pclimora.apiBaseUrl.staging=https://your-host/api/v1/
```

or in your user-level `%USERPROFILE%\.gradle\gradle.properties`, or in CI with `ORG_GRADLE_PROJECT_climora.apiBaseUrl.staging`. A URL must start with `https://` and end with `/`. Cleartext traffic is disabled in every variant, so a local backend needs HTTPS (for example through a tunnel).

## Firebase configuration

No Firebase files are committed, and the app builds without them. To enable Firebase for a variant:

1. In that environment's Firebase project, register an Android app with the variant's application ID.
2. Save its file as `app/src/<variant>/google-services.json`.

Variants without a file are built without Firebase configuration. CI must write these files from its secret store. A file at `app/google-services.json` is not used.

## Security notes

- The token is encrypted with an AES-GCM Keystore key. Only ciphertext is stored.
- Backup and device-to-device transfer are disabled.
- The app declares only `INTERNET`. The Firebase Messaging library merges its own permissions into the final manifest, including `POST_NOTIFICATIONS`. Nothing is requested at runtime.
- No provider keys or backend secrets belong in the APK.

## Known limitations

- Screens are placeholders. No API endpoints are called, and no Retrofit service interfaces exist.
- Sign-in and registration collect no input.
- The messaging service ignores tokens and messages. There are no notification channels.
- Not yet built: caching, resource repositories, location, forced update, API error mapping, the `GET` retry rule, and opening Alerts from a notification.
- The theme is a placeholder until the design system exists.
- The skipping of `google-services` tasks for unconfigured variants needs checking once a first real Firebase file is added.

## Outstanding decisions

| ID | Item | Current proposal, not approved |
|---|---|---|
| OD-18 | Minimum SDK, devices, Google Play services | `minSdk 26` (Android 8.0, the first with notification channels), `targetSdk` and `compileSdk` 37. Device coverage for intended users has **not** been checked |
| OD-06 | Firebase registration API | Service stub only |
| OD-01, OD-02 | Hosting and domain | Placeholder URLs |
| OD-19, OD-21 | Distribution and signing key custody | Release left unsigned |
