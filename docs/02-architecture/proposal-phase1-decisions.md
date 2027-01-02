# Proposal: Phase 1 implementation decisions

| Field | Content |
|---|---|
| Status | **Proposed. Not approved** |
| Date | 2 January 2027 |
| Affects | OD-03, 04, 06, 07, 13, 14, 15, 18, 19, 21 in [Architecture decisions](architecture-decisions.md#implementation-decisions) |

Hosting (OD-01) and domain (OD-02) are left for a later proposal. Prices and plan limits were read from public pages on 2 January 2027 and can change. Confirm them before paying. Approving a row does not mark its checks as done.

## Project Lead and operations

| ID | Proposal | Check before it is final |
|---|---|---|
| OD-13 Ownership | The DevOps Engineer owns servers, CI/CD, backups and monitoring. The Project Lead is the backup and holds recovery access | Name both people and confirm their capacity |
| OD-14 Schedule | No date is proposed: the course deadline is not recorded. The Project Lead records it and each member's weekly hours. Stop adding features two weeks before it | Deadline: ______ |
| OD-19 Distribution | Signed APK on GitHub Releases with a SHA-256 checksum and the forced-update check. Register for Android developer verification: a free limited distribution account covers up to 50 authorised devices; wider distribution needs a full account (US$25 once) | Confirm the repository's releases are reachable by testers |
| OD-21 Signing key | Release key kept offline, with two encrypted copies held separately. Custodians: Project Lead and DevOps Engineer. Never committed. Passwords in the team password manager | Test restoring from a backup copy |

Android developer verification starts its global rollout in January 2027 ([Android Developers Blog](https://developer.android.com/blog/posts/android-developer-verification-2027)), so OD-19 and OD-21 should be settled before the first release.

## Architect, backend and Android

| ID | Proposal | Check before it is final |
|---|---|---|
| OD-03 Email | Brevo free plan over SMTP (300 emails a day), needing no new package. Mailpit or the array mailer locally | Free-plan emails carry a "Sent with Brevo" mark. OD-20 requires plain text with **no links**: send a real test and reject Brevo if it adds a link. Needs a verified sender domain; OD-02 is not part of this proposal |
| OD-04 Places | A bundled list of Nigerian places from GeoNames (CC BY 4.0), using the data in `research/location-data` | Finish the pending name and duplicate reviews. Show the attribution |
| OD-06 Firebase | Approve a time-boxed spike (one week, assumption) by the Android and Backend Developers, using FCM HTTP v1. Output: a written report covering the questions in OD-06 | This approves the spike, not its result |
| OD-07 Compatibility | Keep MySQL 8.4 LTS, which CI tests. Try a maintained Firebase server library on Laravel 13; if it does not install cleanly, call FCM HTTP v1 directly | Record the versions tried |
| OD-15 Monitoring | A free external uptime check on the health endpoint, with alerts to two people. No third-party error tracker in the MVP: use logs and alerts on `failed_jobs` | Confirm the monitor's free terms allow this use |
| OD-18 Devices | `minSdk 26` (Android 8.0) as the app is built today, phones with Google Play services | Survey intended users' phones |

## Sign-off

| Role | Name | Decision | Date |
|---|---|---|---|
| Project Lead (OD-13, 14, 19, 21) | | | |
| System Architect (OD-03, 07, 15) | gabrielgamble484-star| Email, Monitoring, Compatibility Approved| 2 January 2027|
| DevOps Engineer (OD-19, 21) | | | |
| Backend Developer (OD-04, 06) | iniobongezek4@gmail.com | OD-04: Not approved — pending completion of name and duplicate reviews and confirmation of GeoNames attribution. OD-06: Approved — one-week FCM HTTP v1 technical spike only; approval does not extend to its results or implementation. | 2 January 2027 |
| Android Developer (OD-06, 18) | | | |
| Data Analyst (OD-04) | | | |
| Business Analyst (OD-18) | knightking999 | Approved, subject to the phone survey | 2 January 2027 |
