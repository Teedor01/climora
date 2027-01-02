# Decision record: OD-20, email verification and password reset

| Field | Content |
|---|---|
| Status | **Approved** by the Project Manager, System Architect and Security Engineer. Implementation may start. The affected documents were amended on 2 January 2027 |
| Prepared | 31 December 2026 |
| Approvals | Project Manager (31 December 2026), System Architect and Security Engineer (1 January 2027). See Sign-off |
| Context | Android is the only client (ADR-03), with Sanctum tokens (ADR-05). No verification or reset code exists. The design image already shows code entry for verification |
| Options | A: links and web pages. B: links with App Links. C: codes entered in the app. Hybrid: codes to verify, link to reset |
| Decision | **C.** 6-digit verification codes tied to the signed-in user. 8-digit reset codes tied to a `request_id`. Server-side HMAC storage, expiry, 5 attempts, issue limits, atomic consumption. Reset revokes all tokens and sends a notice. No web forms, deep links or App Links |
| Reasoning | No secrets in URLs, no public forms, no scanner-triggered actions, no link host, works when mail is read on another device, one mechanism and one interface |
| Why not A | Needs web forms, sessions, log scrubbing and a confirm step; default broker reset is not atomic and default notifications are not queued |
| Why not B | All of A plus host verification compiled into the APK |
| Why not hybrid | Keeps A's web surface for reset. It is the fallback if C is refused |
| Consequences | Custom security code that must be tested on MySQL. Codes can be socially engineered. An attacker can exhaust a victim's issue limit. Registration still reveals taken emails. A sender domain and mail provider are still required |

Full analysis: `review-od-20-email-verification.md`.

## What the approval covers

- 6-digit verification codes, 30-minute expiry.
- 8-digit reset codes, 15-minute expiry, bound to the request.
- Single use, secure storage and attempt limits.
- Generic forgot-password responses.
- Revocation of all Sanctum tokens after a successful reset.
- Code entry in the Android app, with no email links or deep links.
- The security requirements and test cases in the technical review, except the separate items listed below.

The authentication flows are **not production-ready** until the transactional mail provider, hosting, sender domain and actual email delivery have been verified.

## Contract changes (approved, not yet applied)

| Endpoint | Change |
|---|---|
| `POST /auth/register` | No shape change. Sends a code |
| `POST /auth/email/resend` | No shape change. Sends a code |
| `POST /auth/email/verify` | **New.** Token. `{ code }`. 204, 422, 429 |
| `POST /auth/forgot-password` | 202 gains `data.request_id` |
| `POST /auth/reset-password` | **New.** Public. `{ request_id, code, password, password_confirmation }`. 204, 422, 429 |
| Errors | New code `invalid_or_expired_code` |
| "Verified accounts" convention | `verify` is in the authentication group and works while unverified |

## Documents amended on 2 January 2027

| Document | Change |
|---|---|
| `02-architecture/architecture-decisions.md` | OD-20 outcome |
| `03-technical-specs/authentication.md` | Sections 1 to 3; resolve "other" versus "all" tokens on reset |
| `03-technical-specs/api-specification.md` | Table above; remove the signed utility pages sentence |
| `03-technical-specs/database-schema.md` | Add `email_codes`; note `password_reset_tokens` unused; no session table needed for utility pages |
| `02-architecture/backend-architecture.md`, `03-technical-specs/technology-stack.md` | Utility pages reduce to the privacy notice |
| `diagrams/10-authentication-flow.md` | New flows |
| `05-quality/security-requirements.md`, `testing-strategy.md` | Code threats and tests |
| `04-operations` | Mail settings, trusted proxies, log rules |
| `design/` | Reset screens and verification button label |

## Not part of OD-20

Each needs its own decision. None is approved here, and implementation must not include it without one.

| Item | Until decided |
|---|---|
| Password minimum | **Settled separately on 2 January 2027: 8 characters**, replacing 10. No composition rules. See below |
| Breached-password check and its behaviour when the service is down | Optional, as `authentication.md` says now. Not added |
| Change the password hasher to Argon2id | Keep the current hasher. Rejecting input over 72 bytes may be proposed with it |
| Delete unverified accounts after 7 days | No deletion |
| Accept that registration reveals a taken email, or redesign it | Open risk. The approval covers forgot-password responses only |
| Add a change-email endpoint | Not built |
| Add a mail transport package | No new dependency |
| Choose the mail provider (OD-03), host (OD-01) and sender domain (OD-02) | Open. Required before production |
| Move from the single VPS (ADR-11) | ADR-11 stands |

## Sign-off

| Role | Name | Decision | Date |
|---|---|---|---|
| Project Manager | | Approved Option C as the technical direction | 31 December 2026 |
| System Architect | | Approved | 1 January 2027 |
| Security Engineer | | Approved | 1 January 2027 |

The System Architect and Security Engineer approvals are recorded as reported by the Project Manager. Each approver can add their name.

## Password minimum

The minimum is **8 characters**. This is a deliberate deviation from NIST SP 800-63B-4, which asks for at least 15 where a password is the only factor. Sign-in throttling applies. It was decided after OD-20 and is not part of the 1 January approval.
