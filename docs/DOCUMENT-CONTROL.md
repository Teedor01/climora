# Document control

| Item | Value |
|---|---|
| Title | Climora System Architecture Document |
| Version | 3.0 |
| Status | **Approved architectural baseline** |
| Approved by | Climora project team |
| Approval date | 1.0 not recorded. 2.0 and 3.0 recorded 26 December 2026. |
| Revision date | 30 December 2026. Version 3.0 is the approved baseline, 3.1 awaits approval |
| Document owner | System Architect |

## Version history

| Version | Summary |
|---|---|
| 1.0 | Approved architectural baseline |
| 2.0 | Trained ML model as primary recommendation engine (ADR-14 supersedes ADR-09) |
| 3.0 | Proactive Smart Alerts (ADR-15), model outputs kept in the backend and failure responses (ADR-16), single repository (OD-25) |
| 3.1 (proposed, 30 December 2026) | PHP 8.4.1 minimum recorded (OD-08 still pending). Staging environment with mandatory HTTPS, pre-migration backup and rollback. Health check placement and clock skew. Worker listens on `default` until other queues have jobs. Notification default approval recorded as pending. Historical implementation log restored |
| 3.2 (proposed, 2 January 2027) | OD-20 settled: verification and reset use emailed codes (approved 1 January 2027). Password minimum 8. New `email_codes` table and two endpoints |

## Versions awaiting approval

Review requested on 2 January 2027. Until both roles approve, 3.0 remains the approved baseline. 3.1 records the PHP minimum while OD-08 has its own [proposal](02-architecture/proposal-od-08-php-runtime.md).

| Version | System Architect (name, decision, date) | Project Lead (name, decision, date) |
|---|---|---|
| 3.1 | | Teedor01, approved, 2 January 2027 |
| 3.2 | | Teedor01, approved, 2 January 2027 |

## Change control

1. A change is raised as a pull request that states the reason and the affected documents.
2. Changes to the technology stack, module boundaries, database schema, API contract, security controls or deployment design require a new or superseding decision record.
3. The System Architect and Project Lead approve the change.
4. The version history, traceability matrix and affected diagrams are updated in the same pull request.

Editorial corrections increase the minor version. Architectural changes increase the major version.
