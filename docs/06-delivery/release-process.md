# Release process

This process covers releasing the Android APK together with the backend it depends on. Items that depend on implementation decisions are marked.

## 1. Versioning

| Item | Rule |
|---|---|
| App version | A version name for people and an increasing version code for the platform. The scheme is decided in Phase 1 |
| API | Versioned in the URL (`/api/v1`). Additive changes only within a version |
| Compatibility | Installed apps are not updated automatically, so the backend must keep serving the oldest supported app. The minimum supported version is a server setting returned by `GET /app-config` and enforced with `426` |

Recommendation models are versioned separately from the app and backend. A model is released only after its evaluation report is approved, and can be rolled back.

## 2. Signing and key custody

| Item | Rule |
|---|---|
| Release key | One release signing key signs every release. Losing it prevents updates to installed apps, so it needs documented backup and two custodians (OD-21) |
| CI | The key and passwords are CI secrets. CI signs the release build. Developers do not hold the release key |
| Other variants | `debug` and `staging` builds use separate keys |
| Checksum | A SHA-256 checksum is published with each APK so users can verify the file |

## 3. Distribution (OD-19 and ADR-13)

| Option | Notes |
|---|---|
| Direct download of the APK with a published checksum | Users must allow installing from the source they use, and may see platform warnings for apps not installed from a store. No automatic updates. Platform behaviour on target devices is UNVERIFIED |
| Google Play closed or internal testing | Store-managed updates. Needs a store account and its requirements, not assessed here |
| A mix | Possible |

The release process below is channel-independent. The channel decision must name an owner for hosting the APK, announcing updates and removing a faulty version.

## 4. Update policy

| Situation | Action |
|---|---|
| Normal release | Publish the new APK. Raise `latest_version` in the server configuration |
| Breaking backend change | Never done without raising `min_supported_version` first and giving users time to update |
| Faulty release | Stop distributing it. Publish a fixed version. If the fault is dangerous, raise `min_supported_version` so old apps show the update screen. Installed apps cannot be rolled back remotely |

## 5. Release steps

| Step | Owner role |
|---|---|
| 1. Freeze scope and update the documentation and traceability matrix | Project Lead, Business Analyst |
| 2. Deploy the backend release candidate to staging and run backend smoke checks | DevOps Engineer |
| 3. Build and sign the Android release candidate with the staging backend configuration for testing, then the production configuration for the final build | DevOps Engineer, Android Developer |
| 4. Run the device matrix, push tests, security and accessibility checks | QA Engineer, testers |
| 5. Fix defects and repeat steps 2 to 4 as needed | Developers |
| 6. Deploy the backend to production, then run the production smoke checks | DevOps Engineer |
| 7. Distribute the APK through the chosen channel with release notes and checksum | DevOps Engineer, Project Lead |
| 8. Record approval and the released versions | QA Engineer, Project Lead |

Backend first, then the app: the production backend must already support the new app before it is distributed.

## 6. Release checklist

| Check | Detail |
|---|---|
| Version | Version name and code are as intended and higher than the previous release |
| Signature | The APK is signed with the release key |
| Checksum | The published checksum matches |
| Clean install | Installs and starts on a clean device |
| Upgrade | Installs over the previous release, keeps the session or asks for sign-in as designed |
| Backend | Production smoke checks pass. `GET /app-config` returns the intended versions |
| Permissions | Only the declared permissions are present. Prompts appear only after user action |
| Push | A test alert reaches at least one device on each tested Android version |
| Logging | No token, registration identifier or coordinates in release logs |
| Documentation | Release notes written. Privacy notice matches the app |
| Approval | QA Engineer and Project Lead sign-off recorded |
