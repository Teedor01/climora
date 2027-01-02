# Security requirements

Security is layered: HTTPS and token authentication between the app and the API, validation, authorisation and rate limits in the backend, least privilege in the data layer, careful handling of secrets and logs, and safe storage and permission use in the Android app. Authentication details are in [Authentication](../03-technical-specs/authentication.md).

## 1. Backend controls

| Area | Control |
|---|---|
| Transport | HTTPS only. HTTP redirects. HSTS is enabled after staging confirms certificate renewal |
| Authentication | Sanctum tokens, hashed at rest, revocable per installation, with a configured expiry |
| Input | Eloquent and the query builder use bound parameters. Explicit fillable fields on models. Form Requests on every write endpoint. No raw SQL with concatenated input |
| Authorisation | Scoped queries through the signed-in user plus policies. Another user's id returns 404 |
| Rate limiting | Named limiters from the [API specification](../03-technical-specs/api-specification.md#5-rate-limits) return 429 with `Retry-After` |
| Account codes | One-time codes stored as HMAC, expiring, 5 attempts, issue limits, atomic consumption. Never logged or placed in URLs. Account emails contain no links |
| Utility pages | The privacy notice page is static and sets restrictive CSP, frame and content-type headers |
| Error output | Errors reveal only a request id. `APP_DEBUG` is false in production |
| Secrets | In server environment files outside the web root with restricted permissions, never committed. Staging and production use different keys. The Firebase service account is limited to sending messages. `APP_KEY` is backed up separately, since losing it invalidates encrypted values |
| CI secrets | Held in the CI secret store. Secret scanning runs on every push |
| Database | A dedicated application user with only the privileges the application needs, listening on localhost, no remote root login. Backups are encrypted |
| Dependencies | Lock files committed. `composer audit` in CI. Updates reviewed before merging |
| Logging and audit | A `security` channel records sign-in failures and successes, password changes, deletion requests, registration changes and rule changes. Entries hold user id and request id, never passwords, tokens, push registration identifiers or coordinates. Password-reset queue payloads are encrypted. A separate audit table is not created. Logs are kept 14 days |
| Server | Firewall limited to ports 80, 443 and SSH. SSH keys only. Automatic security updates |
| File uploads | None in the MVP. Any future upload needs its own review |

## 2. Android app controls

| Area | Control |
|---|---|
| Token | Encrypted with a non-exportable Keystore key. Never in logs, preferences or the cache |
| Network | HTTPS only through the network security configuration. System certificate trust. Certificate pinning is not used initially because rotation would lock out installed apps |
| Backups | App backup disabled for token and cache data |
| Permissions | Only internet, network state (optional), notifications and approximate location. No precise or background location |
| Components | No exported activity, service or receiver except those the platform requires (the messaging service and the launcher entry). Notification taps use explicit internal intents |
| Deep links | None accepted from outside in the MVP. Push routes are mapped to known internal screens and unknown routes are ignored |
| Web content | The app does not embed web views |
| Logging | Release builds do not log tokens, registration identifiers, coordinates or response bodies |
| Build | Release builds are shrunk and signed. No secret is embedded. Firebase configuration is public project identification |
| Update integrity | Releases are signed with one release key. A SHA-256 checksum is published with each APK. The app shows an update-required screen for unsupported versions |
| Clipboard and screenshots | Not restricted in the MVP. No sensitive secret is displayed |
| Data on the device | Last-response cache in app-private storage, cleared with the token |

## 3. Threat model

### Assets

| Asset | Why it matters |
|---|---|
| Accounts and access tokens | Account takeover exposes a user's location and alert settings |
| Location data | Personal data. Exposure reveals where a person lives or travels |
| Push registrations | They allow messages to be sent to a person's phone |
| Firebase service account, environment files, release signing key | They can send messages as Climora, read the database, or publish a malicious update |
| Alert correctness | A false alert erodes trust. A missed alert defeats the purpose |
| Database and backups | Hold every user record |

### Potential attackers

| Attacker | Capability |
|---|---|
| Anonymous internet user or bot | Reaches public endpoints: registration, sign-in, reset, app configuration |
| Credential-stuffing actor | Tries leaked email and password pairs at scale |
| Malicious registered user | Has a valid token and tries other users' ids |
| Modified or repackaged app | An attacker distributes a tampered APK, or runs the real API from a script |
| Compromised or faulty provider | Returns wrong or malicious data |
| Person with access to an unlocked phone | Uses the app of another person |
| Insider or compromised team account | Has repository, CI or server access |

### Attack surfaces

Registration, sign-in and reset endpoints. Every `/api/v1` endpoint. The emailed codes and the privacy page. The push path. Provider responses. The CI pipeline and third-party packages for both the backend and the app. The server and its SSH access. The release signing key. Backups. Log files. The distribution channel for the APK.

### Threats and mitigations

| # | Threat | Mitigation |
|---|---|---|
| T1 | Brute force or credential stuffing on sign-in | Throttling per email and IP, generic failure message, optional breached-password check |
| T2 | Token theft from the phone or its backups | Keystore-encrypted token, backup disabled, short enough expiry, revocation on sign-out and password change |
| T3 | Access to another user's records by changing an id | Scoped queries, policies, 404 for foreign ids, automated isolation tests on every endpoint |
| T4 | Injection through any input | Parameter binding, validation, output escaping |
| T5 | Wrong or malicious provider data | Validation and plausibility bounds, no provider text rendered as markup, alerts only from fresh snapshots |
| T6 | Fake alerts or hijacked push messages | Only server code creates notifications, FCM is authenticated by the service account, the app maps only known routes and message types |
| T7 | Theft of environment files or the service account | File permissions, secrets out of Git, secret scanning, least-privilege service account, documented rotation |
| T8 | Malicious or vulnerable dependency (backend or app) | Lock files, audits in CI, reviewed updates |
| T9 | Denial of service on expensive endpoints | Throttles, heavy work in the queue, provider calls impossible to trigger from a request |
| T10 | Exposure of location data | Coarse storage, no location history, no coordinates in logs or push payloads, deletion on request |
| T11 | Account takeover through password reset | One-time expiring code bound to a `request_id`, attempt and issue limits, identical responses for known and unknown emails, all tokens revoked after reset, notice email. A user can still be tricked into reading out a code |
| T12 | Alerts shown to the next user of a shared phone | Sign-out removes the token, the push registration and cached data. Notifications carry no place name |
| T13 | Backup leakage | Encrypted backups off the server with limited access |
| T14 | Repackaged or tampered APK | Single signing key, published checksum, no secret in the app, the backend treats every client as untrusted. App attestation is FUTURE |
| T15 | Scripted abuse of the API outside the real app | Authentication, rate limits per user and per IP, validation. `X-App-Version` is required for API compatibility enforcement but remains client-supplied and is not a security control |
| T16 | Loss or theft of the release signing key | Offline custody, documented backup, two custodians, a plan to rotate and re-publish (OD-21) |
| T17 | Pipeline or server compromise | Branch protection, review for deployment changes, SSH keys only, firewall limited to web and SSH |
| T18 | Tampered or wrong model file | Deploy only reviewed versions, verify a checksum, record `model_version`, keep the previous version |
| T19 | A language layer (if adopted) invents advice or leaks data | Structured input without personal data, output checks, template fallback, processor review |
| T20 | Model outputs exposed through an API, export or push | Explicit response field lists, internal columns hidden, TC-44 |

## 4. Privacy and Nigerian data protection

The Nigeria Data Protection Act 2023 and the 2025 Directive apply. The Directive was issued on 20 March 2025 and came into effect on 19 September 2025, replacing the earlier regulation, according to the sources in [External services](../03-technical-specs/external-services.md#4-references). This documentation gives design measures, not legal advice. Exact articles, registration thresholds and cross-border rules are UNVERIFIED and must be confirmed with the supervisor or university counsel before launch (OD-11).

| Obligation as summarised by regulator and law-firm guides | Climora measure |
|---|---|
| Lawful basis | Contract for the account. Consent for location and push, recorded with a timestamp and not bundled with the account |
| Consent that is specific, informed and freely given | Separate, explained controls for location and notifications, each off until the user acts. The Android system prompts are additional to, not a replacement for, the in-app explanation and consent record. The privacy notice states what is collected and why |
| Data minimisation | Approximate location only, stored at about 1 km, only the cell centre sent to the weather provider, no location history, no continuous tracking, no device identifiers beyond the push registration and a device name |
| Purpose limitation | Data is used for weather, briefings and alerts only. No advertising and no sale |
| Automated recommendations | The privacy notice states that recommendations are model-generated. User data is not used to train the model |
| Retention limits | Defined periods in [Data architecture](../02-architecture/data-architecture.md#4-data-retention), enforced by scheduled pruning |
| Data subject rights (access, correction, erasure, portability, objection, withdrawal of consent) | Access and portability: `GET /me/export`. Correction: profile, preference and location screens. Erasure: `DELETE /me`. Withdrawal of consent: switch off push, and remove the location with `DELETE /location` |
| Security of processing | Sections 1 to 3 of this document |
| Processors and transfers | The privacy notice names Open-Meteo, Google Firebase, the hosting provider and the email provider. Open-Meteo receives only cell coordinates with no user identifier. Firebase receives the push registration and the message content. The push body never contains the place name. Cross-border transfer rules are UNVERIFIED and need review |
| Breach response | A written incident procedure naming who investigates, how affected users and the regulator are told, and the deadline the Act sets (UNVERIFIED, confirm) |
| Registration and impact assessment | Whether the project must register with the regulator or carry out a data protection impact assessment depends on thresholds not verified here |
| Children's data | A minimum age for accounts is an implementation decision (OD-11) |
