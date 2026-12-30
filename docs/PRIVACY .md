# Climora Privacy Notice

**Environmental Intelligence and Personal Safety Platform**
Version 1.0 · Draft for security team review · Not yet in effect

> **How to read this draft**
> Climora is an Android application still in development. **Implemented** means the code exists in the repository; it does not mean it is deployed or verified. **Planned** means it is designed but not built. **Pending** means a decision is still needed.

## 1. Introduction

Climora is intended to turn weather and environmental data into daily briefings, recommendations and safety alerts. This notice describes how personal information is handled now and how it is planned to be handled.

## 2. Data Controller

**Pending confirmation.** The legal entity acting as data controller has not been confirmed.

Climora is an academic software project developed by Computing Group 6, Department of Computer Science, University of Uyo, Nigeria. This does not by itself establish that the group or the University is the data controller. See [section 15](#15-contact-us).

## 3. Information We Collect and Why

| Information | Details | Purpose | Status |
|---|---|---|---|
| Account | Name, email address, hashed password, account identifier | Account management and sign-in | Database implemented; registration and sign-in planned |
| Sign-in token | Token identifying a signed-in session | Keeping you signed in | Storage implemented; issuing at sign-in planned |
| Consent record | Time of consent, privacy notice version | Recording consent | Database fields implemented; recording planned |
| Settings | Timezone, units, notification and quiet-hour settings, alert severity, air-quality choice | Personalisation | Database implemented; user controls planned |
| Alert rules and states | Your alert rules and their current state | Evaluating alerts | Database implemented; evaluation planned |
| App version | Sent with app requests to the Climora server | Compatibility checks | Implemented |
| Location | See section 4 | Local weather and alerts | Planned |
| Push registration | Firebase registration identifier, app version, notification status, last registration time | Delivering notifications | Planned |
| Briefings and notifications | Content, delivery records, read status | Showing your history | Planned |

The Android app includes the Firebase Cloud Messaging software library, but Climora's own code does not yet collect or send a push registration token. Processing by the library itself has not been verified.

## 4. Location Information

**Planned. The app does not currently request location permission or collect location.**

- You will be able to use your device location (with consent) or select a place.
- One saved location is planned per user, with its coordinates rounded to 2 decimal places (approximately 1 km) before storage. A place name and timezone may be stored with it.
- Weather locations are further grouped into cells of 0.1 degree. **Only the cell-centre coordinates are to be sent to Open-Meteo**, not your saved coordinates.
- Climora is designed not to keep a location history or track you continuously.
- You will be able to remove your saved location.

## 5. Notifications

**Planned.** Notifications will be optional. The design includes on/off controls, quiet hours, an alert severity setting and an in-app inbox. Delivery cannot be guaranteed.

## 6. Recommendations and Alerts

**No recommendation or alert engine is currently implemented.**

- Smart Alerts are planned to use deterministic, threshold-based rules.
- **Pending:** the method for briefing recommendations. The MVP is stated to be rule-based, but approved Architecture v3.0 (ADR-14) specifies a trained machine-learning model as the primary recommendation engine. This conflict must be resolved before publication.

Recommendations will be general information, not medical advice or a replacement for official weather warnings.

## 7. Security

Implemented in code, not yet independently verified:

- The server hashes passwords set through its user model.
- The Android app blocks unencrypted (cleartext) network traffic.
- The Android app has code to encrypt the sign-in token using an Android Keystore key.
- Android backup and device transfer of app data are restricted.

Planned: per-user access controls on all endpoints, protection of push identifiers, encrypted off-server backups, and keeping sensitive data out of logs. No system can guarantee absolute security.

## 8. Third-Party Services

| Provider | Information involved | Status |
|---|---|---|
| Firebase Cloud Messaging (Google) | Push registration identifiers and notification payloads | Library included; sending and registration planned |
| Open-Meteo | Cell-centre coordinates for weather and air quality | Planned; suitability for this use pending |
| Email provider | Email address and account verification or password reset messages | **Pending selection** |
| Hosting provider | Data processed by the Climora server and database | **Pending selection** |
| Place search source | Possibly place search text | **Pending selection** |

Push notification content is designed **not to include your place name**, coordinates or email address. Full notification details, including the place name, are to remain in the in-app inbox.

## 9. International Data Transfers

Some providers may process information outside Nigeria. **No transfer arrangements or safeguards are confirmed or recorded as implemented.** Transfer locations, legal basis and safeguards remain subject to provider selection and legal review.

## 10. Data Retention

The periods below are the architecture's baseline and are still **pending confirmation**.

| Data | Intended period | Mechanism status |
|---|---|---|
| Weather and air-quality snapshots | 7 days | Planned |
| Daily briefings | 30 days | Planned |
| Notifications and delivery records | 90 days | Planned |
| Inactive push subscriptions | 30 days after deactivation | Planned |
| Failed jobs | 7 days | Not yet scheduled |
| Account information | Until account deletion | Deletion process planned |
| Application logs | 14 days | Configured in environment templates; not verified in operation |
| Backups | 30 days | 30-day rotation planned. The staging deployment script keeps the 5 most recent pre-migration backups, regardless of age |

Expired sign-in tokens are scheduled for daily removal in code (not verified in operation). Deleted accounts may remain in backups until those backups are removed.

## 11. Your Rights

Subject to the conditions of the Nigeria Data Protection Act 2023, rights may include access, correction, portability, erasure, restriction, objection, withdrawal of consent and protections relating to automated decisions. You may complain to the Nigeria Data Protection Commission.

In-app settings, data export and account deletion are **planned**. A working channel for privacy requests is pending.

## 12. Legal Basis for Processing

**Pending legal review.** The bases below are proposals only.

| Activity | Proposed basis |
|---|---|
| Account and requested services | Contract |
| Device location and push notifications | Consent |
| Security and abuse prevention | Legitimate interests |
| Legally binding requests | Legal obligation |

## 13. Children's Privacy

**Pending decisions:**

- the minimum account age
- whether and how parental or guardian consent will be obtained and verified

No age check or parental consent mechanism is currently implemented.

## 14. Changes to This Notice

This draft will be updated as features and decisions change. The method for notifying users of significant changes is pending.

## 15. Contact Us

- **Data controller and contact details:** pending confirmation
- **Proposed email:** climorasupport@gmail.com (pending; not a confirmed official address)
- **Project:** Climora, Department of Computer Science, University of Uyo, Nigeria
