# Authentication

Climora uses token-based authentication for the Android app with Laravel Sanctum personal access tokens (ADR-05). There are no browser sessions, cookies or CSRF tokens in the API. Diagram: [Authentication flow](../diagrams/10-authentication-flow.md).

## Implementation status — 28 December 2026

The current backend foundation establishes the initial user model and database
support for authentication. It does not yet constitute a complete
end-to-end authentication implementation.

Implemented:
- The `User` model uses Laravel Sanctum's `HasApiTokens` trait.
- The `User` model implements Laravel's `MustVerifyEmail` contract.
- The user model supports `name`, `email`, `password` and `timezone`
  mass assignment.
- The user model casts `email_verified_at`, `password` and `consented_at`
  appropriately.
- The users table has the Climora authentication fields, including
  `timezone`, `consented_at` and `privacy_policy_version`.
- The initial migrations for user preferences, alert rules and alert states
  have been applied.
- Database constraints enforce alert-state ownership by requiring its
  `user_id` and `alert_rule_id` to identify the same user's alert rule.

Not yet implemented:
- Registration and sign-in endpoints.
- Token issuance and revocation workflows.
- Email verification delivery and handling.
- Password reset and password change endpoints.
- Account deletion workflow.
- Authentication controllers, requests, policies and related API tests.

The account flows and token decisions below describe the intended
architecture. They must not be interpreted as proof that those API flows
are already operational.


## 1. Token model

| Item | Decision |
|---|---|
| Token type | Sanctum personal access token. Sanctum documents issuing and revoking tokens for mobile applications. Tokens are stored as SHA-256 hashes and do not expire by default (verified) |
| Scope | One token per app installation, named with the device name sent at sign-in |
| Abilities | Not used. All tokens belong to the user and carry the same rights |
| Expiry | A token expiry is configured. 90 days is the default (ASSUMPTION, OD-16). Expiry ends the session and the app shows sign-in |
| Revocation | Sign-out revokes that installation's token. Password change and password reset revoke the user's other tokens. Account deletion revokes all |
| Push link | An installation's push registration is tied to its token, so revoking the token removes the registration |
| Pruning | Expired tokens are pruned on a schedule |

## 2. Account flows

| Flow | Steps | Notes |
|---|---|---|
| Register | `POST /auth/register` validates input, hashes the password, records privacy consent, creates default preferences and alert rules, queues the verification email, returns a token | The token only unlocks the verification flow until the address is verified |
| Verify email | The emailed signed link opens a minimal page that confirms the address. The app detects the change with `GET /me` on resume, or the user taps a refresh control | Resend is throttled |
| Sign in | `POST /auth/login` checks credentials, returns a token | Throttled per email and IP. One generic failure message |
| Use | Every request carries the bearer token | Unverified accounts get `403 email_unverified` on data endpoints |
| Expired or revoked token | `401 unauthenticated` | The app clears the token and the cache and shows sign-in |
| Sign out | `POST /auth/logout` revokes the token and push registration | The app also clears local data |
| Forgot password | `POST /auth/forgot-password` sends an email whatever the address | Same response for known and unknown emails |
| Reset password | The emailed link opens a minimal page with a form. Submitting sets the password and revokes all tokens | One-time, expiring token from the password broker |
| Change password | `POST /me/password` with the current password | Other installations are signed out |
| Delete account | `DELETE /me` with the password, then a queued deletion job | See [Data architecture](../02-architecture/data-architecture.md#5-deletion-and-user-data-isolation) |

## 3. Email verification and password reset

Both flows start from an emailed link. There is no web application, so the backend serves only the minimum server-rendered pages these links need (OD-20):

| Page | Purpose |
|---|---|
| Verification result | Opened by the signed link. Confirms the address and tells the user to return to the app |
| Password reset form | Opened by the reset link. Accepts the new password |
| Privacy notice and terms | Linked from registration and Settings |

Alternatives, none selected:

| Alternative | Trade-off |
|---|---|
| One-time codes typed into the app | No web pages and no links, but custom code to write, store, expire and throttle |
| Android app links that open the app from the email | Smoother experience, but needs a hosted verification file and a fallback page for phones without the app |

Whichever option is chosen, emailed tokens are single use, expire, and are throttled, and responses do not reveal whether an address has an account. The reset form posts over HTTPS. Whether it needs a session for form protection is to be confirmed in implementation (UNVERIFIED).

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
| Password rules | At least 10 characters (ASSUMPTION). An optional breached-password check |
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

OD-16 (token lifetime), OD-20 (verification and reset mechanism), OD-24 (cache after expiry).
