# OD-20 technical review: email verification and password reset

Date: 31 December 2026. Status: the Project Manager approved Option C on 31 December 2026. The System Architect and Security Engineer approved it on 1 January 2027. The decision record lists recommendations in this review that are **not** part of OD-20. This review describes the code as it was on 31 December. Its password notes are superseded: the minimum is now 8 characters.

## Verdict

**Reject Option A. Implement Option C, hardened:** emailed one-time codes entered in the Android app, for both verification and password reset, with each reset code bound to the request that asked for it.

Option A can be made secure. It is rejected because this product has only an Android client, and Option A adds a public web surface, secrets in URLs and a link host dependency that codes do not need. The price is custom security code in place of Laravel's broker, so the tests in section 11 are part of the decision.

**Fallback if custom reset codes are refused:** codes for verification, Laravel's broker with a web form for reset, with every modification in section 2.3.

## 0. Baseline and evidence

| Source | Commit | State |
|---|---|---|
| `main` (remote) | `e2797d3` | Architecture, docs, Android shell, design system. **No auth endpoints** |
| `backend` branch | `7322157` | Register, login, logout, change password, `/me`. **Not merged** |
| `Issue-10-Finalizing-hosting,-domain-and-email` | `127b07f` | Proposes Railway and Brevo. **Not merged, not approved** |
| Framework source read | Laravel 13.49.0, Sanctum 4.5.0 (locked versions) | Read, not executed |

No tests, builds or emails were run for this review.

### Implemented, documented and proposed

| Item | Implemented | Only documented or proposed |
|---|---|---|
| Sanctum tokens, 90-day expiry, daily pruning | Yes (`main` config; issued on `backend`) | |
| Register, login, logout, password change, `/me` | `backend` only | |
| `MustVerifyEmail` on `User`, `password_reset_tokens` table | Yes | |
| Verification email, resend, `403 email_unverified` | No | API specification |
| Forgot and reset password | No | API specification, authentication doc |
| Web utility pages | No | OD-20 proposal |
| Mail delivery | `log` mailer only | OD-03 open |
| Queue | Database driver, staging Supervisor worker in scripts | No staging server provisioned (`docs/04-operations/staging.md`) |
| Android sign-in, register, verify, reset screens | No (placeholder) | Architecture screen list, design image |
| Deep links or App Links | None | |

### Defects and contradictions found

On the `backend` branch:

1. Registration sends no verification email and fires no `Registered` event.
2. Registration does not set `privacy_policy_version` and does not create default preferences or alert rules, which the authentication doc requires.
3. `POST /me/password` has no throttle (contract: 5). A stolen token can be used to guess the current password.
4. Logout returns 200 with a message. The contract says 204.
5. No maximum password length. With bcrypt, input past 72 bytes is ignored.
6. Login skips the hash check for unknown emails, so response time can reveal whether an account exists.
7. `GET /user` returns the model directly, against the explicit-field-list rule.
8. Each sign-in adds a token. The documented rule of one per installation is not enforced.

In documents and plans:

9. `authentication.md` section 1 says a reset revokes the user's **other** tokens. Section 2 says **all**.
10. The design image on `main` shows a **6-digit code** for email verification and a **reset link** for passwords. OD-20 recommends links for both.
11. Registration returns a validation error for an existing email, so "responses do not reveal whether an address has an account" is not true of the API as a whole.
12. The Railway proposal conflicts with ADR-11 (single VPS).
13. The staging template says mail "goes to the log" at `LOG_LEVEL=info`. Laravel's log mailer writes at `debug`, so staging mail is expected to be dropped silently.
14. No trusted proxy configuration exists. Behind a platform proxy, client IP throttles and signed URL checks would be wrong.

## 1. The ten questions

| # | Question | Answer |
|---|---|---|
| 1 | Are signed URLs right for verification? | They give integrity and expiry, not single use. Laravel's `EmailVerificationRequest` needs an authenticated user, which an email browser does not have, so a custom controller is required |
| 2 | Is the password broker suitable? | It fits the user model and needs no session. It is not sufficient alone (section 2.2) |
| 3 | Expiry, single use, invalidation? | Server-side row with expiry and `consumed_at`, consumed under a row lock. Section 5 |
| 4 | Revoke all tokens on reset, including the current one? | **Yes, all.** A reset is recovery and there is no trusted current session. A signed-in password *change* keeps the current token, as the code does now |
| 5 | Should Android handle email links? | No. With codes there are none |
| 6 | Are web pages necessary? | Not for verification or reset. A static privacy notice page is still needed |
| 7 | No app on the device? | The code can be read on any device and typed into the app. Climora has no other client (ADR-03) |
| 8 | Expired, invalid, reused, completed? | Section 7 |
| 9 | Email enumeration? | Section 8 |
| 10 | Resend, limits, delivery failure? | Section 8 |

## 2. Assessment of Option A

### 2.1 What is right

High-entropy tokens, a maintained broker that stores only token hashes, a new token replaces the old one, and it works in any browser.

### 2.2 What is wrong or missing

- `PasswordBroker::reset()` checks the token, runs the callback, then deletes the token, **with no lock**. Two simultaneous submissions can both pass.
- The default `ResetPassword` and `VerifyEmail` notifications are **not queued**. Mail latency and failures reach the request, and can show that an account exists.
- Both default notifications expect named web routes that do not exist.
- A signed verification link that acts on `GET` can be triggered by a mail scanner or preview. If an attacker registers your address, that click verifies **the attacker's** account.
- The reset URL carries a token and the email address. nginx access logs record query strings by default.
- A third-party mail service may rewrite links. Several developers report that Brevo's free plan rewrites transactional links through its tracking domain with no setting to stop it. This is community evidence, not tested here. It would put reset tokens in a third party's redirect.
- A public form needs CSRF protection, a session, `Referrer-Policy: no-referrer`, no third-party assets and no-store caching.
- Links depend on a stable HTTPS host (OD-02).

### 2.3 Modifications required if Option A were kept

Confirm button with `POST` for verification; atomic reset under a row lock; queued, encrypted notifications; log scrubbing; the headers above; trusted proxies; a mail provider with link tracking off; an in-app fallback message for completed flows.

## 3. Comparison

| Criterion | A: links and web pages | B: links and App Links | C: codes in app |
|---|---|---|---|
| Secret strength | High | High | Low entropy, protected by attempt limits |
| Secrets in URLs or logs | Yes | Yes | No |
| Public web forms | Verify and reset | Verify and reset (fallback) | None |
| Link scanner risk | Needs a confirm step | Needs a confirm step | None |
| Social engineering | Harder to relay a link | Harder to relay a link | **A code can be read out to an attacker** |
| Android experience | Leaves the app | In app when verified, else browser | Stays in app, some typing |
| Email read on another device | Finish in browser, return to app | Same | Type the code on the phone |
| Infrastructure | Host, pages, sessions | A plus `assetlinks.json` and signing fingerprints | API and mail only |
| Framework support | Broker and signed URLs | Same | **Custom code** |
| Maintenance | Two user interfaces | Two interfaces plus App Links per build variant | One interface, one small service |

### Why B is rejected

B still needs every part of A for devices where the link does not open the app, and adds more. The host is compiled into the APK, so a domain change needs a new APK, and APKs outside a store are not updated automatically. Each build variant has its own application ID and signing certificate to list in `assetlinks.json`, while release signing (OD-21) is open. Custom URL schemes are not a substitute, because another app can claim the same scheme.

### Why A is rejected

See 2.2 and 2.3. Once the required fixes are counted, the advantage of "the framework does it" is much smaller: custom controllers, custom notifications and a locking wrapper are still needed.

### Why the hybrid is second choice

It matches the design image exactly and keeps high-entropy reset tokens. It also keeps the web form, the URL secrets and the link host, and it maintains two mechanisms.

## 4. Design parameters

| Parameter | Verification | Reset |
|---|---|---|
| Code | 6 digits, CSPRNG (`random_int`) | 8 digits, CSPRNG |
| Lifetime | 30 minutes | 15 minutes |
| Wrong attempts per code | 5 | 5 |
| Bound to | Signed-in user | Random `request_id` (UUID v4) held by the requesting app |
| Active codes | Latest only | Up to 3 |
| Issue limit per account | 1 per 60 s, 3 per hour, 10 per day | Same |

With these limits the most an attacker can try on one account is 50 guesses a day. That is a 0.00005% daily chance against 8 digits (0.0015% over 30 days). With 6 digits it would be 0.15% over 30 days, which is why reset uses 8. These are arithmetic bounds that hold only if the limits work under concurrency.

The `request_id` means a stranger's wrong guesses cannot burn your code. A stranger can still use up your issue limit and delay your reset.

NIST SP 800-63B-4 forbids email as a sign-in factor but allows emailed codes for address confirmation and account recovery, valid at most 24 hours, with throttling and a notification after recovery.

Storage, table `email_codes`: `request_id` (unique), `user_id` (cascade delete), `purpose`, `code_hash`, `expires_at`, `attempts`, `consumed_at`, `created_at`. `code_hash` is HMAC-SHA-256 over purpose, request ID and code, with a server-side key. A plain hash of a short code can be searched in full if the database leaks. Compare with `hash_equals`.

## 5. Verification flow

1. `POST /auth/register` creates the account and token (contract unchanged) and queues a code after commit.
2. The app shows the code screen. Unverified accounts get `403 email_unverified` on data endpoints.
3. `POST /auth/email/verify` with `{ "code" }` and the bearer token.
4. In one transaction: lock the latest code row, check purpose, expiry, `consumed_at` and attempts, count the attempt, compare. On success set `email_verified_at` and consume.
5. Return 204. If already verified, return 204 and change nothing.
6. `POST /auth/email/resend` returns 202 and replaces the code.

## 6. Password reset flow

1. The user enters an email. `POST /auth/forgot-password`.
2. The controller validates, creates a `request_id`, queues an encrypted job and returns `202 { "data": { "request_id" } }`. It does **no account lookup**, so known and unknown addresses do the same work.
3. The job looks up the user, applies account limits, stores the hashed code and sends the email. For an unknown address it does nothing.
4. The app keeps `request_id` across restarts and shows code, new password and confirmation fields.
5. `POST /auth/reset-password` with `{ request_id, code, password, password_confirmation }`.
6. Validate the password policy first, so a weak password does not use an attempt.
7. In one transaction: lock the code row, count the attempt, compare. **Commit a failed attempt; do not throw inside the transaction**, or the counter rolls back. On success lock the user row, set the password, set `email_verified_at` if empty, delete **all** tokens (and push registrations when they exist) and consume all of the user's codes.
8. Return 204. Queue a "your password was changed" email.
9. The app goes to sign-in. Other installations receive 401 on their next request and clear their cache.

Login must lock the user row and recheck the password hash before issuing a token. Otherwise a login using the old password can create a token just after the reset deleted them. Password change must also consume open reset codes and send the notice.

## 7. Failure behaviour

| Case | Response |
|---|---|
| Wrong, expired, used, replaced or unknown code or `request_id` | One `422 invalid_or_expired_code`, same text for all. App offers a new code |
| Fifth wrong attempt | Code dies. Same error |
| Too many requests | `429` with `Retry-After` |
| Verification already complete | 204 |
| Reset submitted twice | First succeeds, second gets `invalid_or_expired_code`. The app says to try signing in first, in case the first response was lost |
| Token expired or revoked during verification | 401, sign in again |

## 8. Enumeration, limits and delivery

**Enumeration.** Forgot-password is identical in status, body shape and work for any address. Its per-email limiter is keyed on the submitted text, so a 429 reveals nothing. Login must hash against a dummy value for unknown users. **Registration still reveals that an email is taken.** Removing that means redesigning registration so it issues no token until the email is proven. Recommendation: accept this risk, throttle registration, and record it.

**Limits.** Per account limits above, plus per IP: forgot-password 5 per minute, reset 10 per minute, verify 10 per minute. Many mobile users in Nigeria may share carrier IPs, so keep IP limits as a second layer and watch for false blocks. Add a global daily send ceiling with an alert, because a provider's free daily quota can be used up by abuse.

**Delivery.** Notifications implement `ShouldQueue` and `ShouldBeEncrypted`, dispatch after commit, and use `shouldSend` to skip consumed or expired codes. Suggested: 4 tries with backoff 10, 30, 90 seconds; transport timeout 10 seconds, below the worker's 120 and `retry_after` 180. Record failures in `failed_jobs`, alert on them and prune them. A retry after an uncertain send can deliver the same code twice, which is harmless. The app says "if the address is registered, a code is on its way", shows a resend countdown and tells users to check spam. It never claims delivery.

**Logs.** Never log codes, passwords, tokens or request bodies for these routes. Never put them in URLs. Email templates must be plain text with **no links**: Laravel's default mail layout links to `APP_URL`.

**Passwords.** The documented minimum is 10. NIST SP 800-63B-4 requires at least 15 where the password is the only factor. Recommend 15 with no composition rules; if the team keeps 10, record it as a deliberate deviation. Block breached passwords (`Password::uncompromised()` calls an external service, so decide what happens when it is down). Use Argon2id, or reject input over 72 bytes while on bcrypt.

**Account squatting.** Delete accounts unverified after 7 days (new retention rule, needs approval). A reset on an unverified account hands it to the mailbox owner and revokes the other party's tokens.

**Typo in email.** No change-email endpoint exists. Until one does, the user deletes the unverified account (`DELETE /me`, also not built).

## 9. Required changes

**Backend**

- Merge the `backend` branch and fix defects 1 to 8.
- Add `email_codes` migration, one code service, the endpoints above, `verified` enforcement, named rate limiters, two code notifications and one password-changed notification.
- Schedule pruning of codes and unverified accounts.
- Configure trusted proxies for the chosen host.
- The `password_reset_tokens` table becomes unused. Leave it.

**Android**

- Register, sign-in, verify, forgot and reset screens using the existing `ClimoraTextField`, `ClimoraPasswordField` and buttons.
- Retrofit interfaces, error mapping for `invalid_or_expired_code`, `email_unverified` and 429, resend countdown, persisted `request_id`.
- One code field that accepts paste and autofill, drawn as boxes if wanted. Six separate inputs are harder for screen readers.
- No manifest, App Link or permission change.
- Designer: replace "Send Reset Link" with a code flow and correct "Send Code Link" on the verification screen.

## 10. Infrastructure and integrations

| Need | Note |
|---|---|
| Transactional mail provider (OD-03) | Required by every option |
| Domain for the sender address (OD-02) | Still required, for SPF, DKIM and DMARC. Codes remove the link host dependency, not this |
| HTTPS API | Required regardless |
| Queue worker and scheduler | Must run wherever the backend is hosted |

**Railway and Brevo proposal.** Railway's documentation says outbound SMTP is only available on Pro and above. On a lower plan, mail needs an HTTPS API transport, which means a new Composer package and therefore approval. A platform subdomain gives no DNS control, so the proposal's "no domain needed" does not extend to email. It also needs an ADR-11 amendment. On the approved VPS, an SMTP relay needs no new package; confirm the host allows the port.

Choose a provider by: allowed by the host, authenticated sending domain, delivery logs, no unwanted rewriting, daily quota, and where data is processed (OD-11). Codes in link-free email are much less exposed to link tracking.

## 11. Test cases

| ID | Test |
|---|---|
| T1 | Code is stored only as HMAC; no plaintext in `jobs`, `failed_jobs` or logs |
| T2 | Expired, consumed, replaced, wrong-purpose and unknown values give the same error |
| T3 | Fifth wrong attempt kills the code; counter survives the failed request |
| T4 | Parallel submissions on MySQL: one success only, attempts never exceed 5 |
| T5 | Parallel login and reset leaves no token issued with the old password |
| T6 | Reset deletes every token; change password keeps only the current one |
| T7 | Known and unknown forgot-password give the same status, shape and 429 behaviour; compare timings |
| T8 | Account, email and IP limits, including through the real proxy |
| T9 | Weak password does not use an attempt |
| T10 | Provider failure retries, lands in `failed_jobs`, and never changes the HTTP response |
| T11 | Unverified user gets 403 on data endpoints and can still verify |
| T12 | Android: paste, rotation, process death, offline, TalkBack, 200% font |
| T13 | Staging: real delivery to Gmail, Outlook and one institutional address, with time and spam placement recorded |

SQLite ignores row locks, so T4 and T5 must run with `phpunit.mysql.xml`.

## 12. Dependencies

**Before coding:** merge of the `backend` branch (OD-20 is now approved).

**Start now, in parallel, and finish before the flow counts as done:** OD-01 host, OD-02 sender domain, OD-03 provider and transport. Send one real email from the staging host in the first week. Coding can use `Mail::fake()`, but do not leave this integration to the end.

**Can wait:** OD-19, OD-21, App Links, OD-16 (keep 90 days), change-email.

## 13. What would change this verdict

A web client, a decision that the team cannot maintain and test the code service, or evidence in usability testing that users cannot complete code entry.

## Sources

- https://pages.nist.gov/800-63-4/sp800-63b.html
- https://docs.railway.com/networking/outbound-networking
- https://github.com/elan-registry/registry/issues/2147 (community report on Brevo link rewriting)
- https://developer.android.com/training/app-links/verify-applinks
- https://www.brevo.com/products/transactional-email/
