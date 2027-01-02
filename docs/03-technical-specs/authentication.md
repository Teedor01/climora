# Authentication

Climora uses token-based authentication for the Android app with Laravel Sanctum personal access tokens (ADR-05). There are no browser sessions, cookies or CSRF tokens in the API. Diagram: [Authentication flow](../diagrams/10-authentication-flow.md).

## Implementation status — 1 January 2027

> **The code does not yet follow the approved design.** OD-20 (approved 1 January 2027) replaces emailed links with codes, and the password minimum is now 8. The backend described below still uses signed links, web reset pages and a 10-character minimum. Sections 1 to 7 describe the approved design.

The current backend implements the core account lifecycle, but not the complete identity and account-management scope.

Implemented in the backend source:
- Registration validates the required fields, records privacy consent, creates default preferences and issues a Sanctum token with a 90-day default (OD-16 assumption).
- Registration queues a signed, expiring (60-minute default) email-verification notification after the account transaction commits.
- Registration creates the eight documented warning/critical rules for heat, UV, rain and strong wind from `config/climora.php`. These values are explicitly marked as assumptions in the backend architecture and still require Data Analyst and Business Analyst review. Preventive `info` rules and humidity thresholds remain unconfigured because OD-36 leaves their trigger values open.
- `POST /auth/email/resend` queues another verification email and is limited to three requests per user per hour.
- The signed verification link confirms the email address and displays a minimal result page.
- `GET /me` exposes only the profile and verification fields and remains available to an unverified account.
- The `verified.api` middleware returns `403 email_unverified` and is available for data and settings routes. Such routes must be registered behind this middleware.
- Sign-in issues a token even when the account is unverified; the token is limited to the verification and explicitly permitted account flows.
- Sign-out revokes the current installation token.
- Password change requires the current password and revokes the user's other tokens.
- `POST /auth/forgot-password` returns the same accepted response for known and unknown addresses and queues a password-reset email for an existing account.
- The password-reset page uses Laravel's one-time password broker token. Successful reset changes the password and revokes all access tokens.
- API requests require a valid `X-App-Version` header. Versions below the configured minimum receive `426 app_update_required`.

Not yet implemented or not fully verified:
- The production transactional email provider remains unselected (OD-03). The local `.env.example` uses the array mailer to avoid logging signed account links; queued email delivery must be verified after a real provider is configured.
- Account deletion, data export and push-registration cleanup are not yet implemented.
- The wider data and settings API endpoints listed in the API specification remain outstanding.
- End-to-end delivery, queue retries and production mail configuration require environment-level verification.

The design below is authoritative. A feature listed as implemented above is not considered production-verified until its tests and deployment checks pass.


## 1. Token model

| Item | Decision |
|---|---|
| Token type | Sanctum personal access token. Sanctum documents issuing and revoking tokens for mobile applications. Tokens are stored as SHA-256 hashes and do not expire by default (verified) |
| Scope | One token per app installation, named with the device name sent at sign-in |
| Abilities | Not used. All tokens belong to the user and carry the same rights |
| Expiry | A token expiry is configured. 90 days is the default (ASSUMPTION, OD-16). Expiry ends the session and the app shows sign-in |
| Revocation | Sign-out revokes that installation's token. Password change revokes the user's other tokens. Password reset revokes **all** tokens. Account deletion revokes all |
| Push link | An installation's push registration is tied to its token, so revoking the token removes the registration |
| Pruning | Expired tokens are pruned on a schedule |

## 2. Account flows

| Flow | Steps | Notes |
|---|---|---|
| Register | `POST /auth/register` validates input, hashes the password, records privacy consent, creates default preferences and alert rules, queues a verification code, returns a token | The token only unlocks the verification flow until the address is verified |
| Verify email | The user types the 6-digit code; `POST /auth/email/verify` | Resend replaces the code and is throttled |
| Sign in | `POST /auth/login` checks credentials, returns a token | Throttled per email and IP. One generic failure message |
| Use | Every request carries the bearer token | Unverified accounts get `403 email_unverified` on data endpoints |
| Expired or revoked token | `401 unauthenticated` | The app clears the token and the cache and shows sign-in |
| Sign out | `POST /auth/logout` revokes the token and push registration | The app also clears local data |
| Forgot password | `POST /auth/forgot-password` returns a `request_id` and queues the account lookup and email | Same response and same work for known and unknown emails |
| Reset password | The user types the 8-digit code and a new password; `POST /auth/reset-password` | Revokes all tokens and sends a notice |
| Change password | `POST /me/password` with the current password | Other installations are signed out, open reset codes are consumed, a notice is sent |
| Delete account | `DELETE /me` with the password, then a queued deletion job | See [Data architecture](../02-architecture/data-architecture.md#5-deletion-and-user-data-isolation) |

## 3. Email verification and password reset

Both flows use one-time codes typed into the app (OD-20). Emails are plain text with **no links**. There are no deep links, App Links or web forms. The only web page is the privacy notice and terms.

| Parameter | Verification | Reset |
|---|---|---|
| Code | 6 digits, cryptographically random | 8 digits, cryptographically random |
| Lifetime | 30 minutes | 15 minutes |
| Wrong attempts per code | 5 | 5 |
| Bound to | Signed-in user | `request_id` (UUID v4) held by the requesting app |
| Active codes | Latest only | Up to 3 |
| Issue limit per account | 1 per 60 s, 3 per hour, 10 per day | Same |

| Rule | Detail |
|---|---|
| Storage | Table `email_codes`. Only an HMAC-SHA-256 of purpose, request ID and code, with a server-side key. Compared in constant time |
| Consumption | Atomic, under a row lock. A failed attempt is committed so the counter survives |
| Failure | Wrong, expired, used, replaced or unknown values all give `422 invalid_or_expired_code` |
| Password check | Validated before the code, so a weak password does not use an attempt |
| Sign-in and reset | Sign-in locks the user row and rechecks the password hash before issuing a token |
| Enumeration | Forgot-password behaves identically for any address. Registration still reveals a taken email (open risk) |
| Delivery | Queued, encrypted notifications, sent after commit |
| Logs | Codes, passwords, tokens and request bodies of these routes are never logged or put in URLs |

These flows are not production-ready until the mail provider, hosting, sender domain and real delivery are verified (OD-01 to OD-03).

## 4. Token storage on the phone

| Rule | Detail |
|---|---|
| Encryption | The token is encrypted with a symmetric key generated inside the Android Keystore and never exported. The ciphertext is kept in app-private storage. The Jetpack security-crypto library is deprecated and is not used (verified). Using a wrapper library is open |
| Never stored in clear | Not in plain preferences, not in logs, not in crash reports, not in the cache |
| Backups | App backup is disabled for this data so tokens and cached responses do not leave the device through backups |
| Failure | If decryption fails (for example after a device restore), the app treats the user as signed out |
| Sign-out | Token, cache and push registration are removed |

## 5. Passwords and account protection

| Item | Decision |
|---|---|
| Password rules | At least 8 characters, no composition rules. An optional breached-password check |
| Hashing | The framework hasher (bcrypt by default in Laravel, UNVERIFIED for 13). Argon2 is acceptable if configured |
| Brute force | Throttling per email and IP, generic error message |
| Device checks | App attestation or integrity checks are FUTURE. They are not required. The backend treats every client as untrusted |

## 6. Authorisation

| Resource | Rule | Enforcement |
|---|---|---|
| Profile, preferences, location | Only the owner | Loaded from the signed-in user's relationship. Policies |
| Alert rules and states | Only the owner. Thresholds inside configured bounds | Relationship scope, policy, Form Request bounds |
| Notifications and deliveries | Only the owner | Relationship scope and policy |
| Push registrations | Only the owner, only this installation's own registration | Token link and policy |
| Briefings | Only the owner | Relationship scope |
| Weather snapshots | Shared data with no user content | Read through the user's own cell only |

A user asking for a record that is not theirs gets 404. There is no administrator interface in the MVP, so no administrator role exists to attack. Operations use the server and database directly under the controls in [Security requirements](../05-quality/security-requirements.md).

## 7. Open items

OD-16 (token lifetime), OD-24 (cache after expiry).
