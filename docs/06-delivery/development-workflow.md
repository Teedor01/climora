# Development workflow

This document describes engineering responsibilities by role. It names no individuals. The Project Lead records which person holds which role in the project plan, outside this documentation. One person may hold several roles, but a person must not review or approve work they produced.

## Roles

| Role | Responsibility |
|---|---|
| Project Lead | Scope, plan, acceptance, risks, release approval together with the QA Engineer |
| System Architect | Architecture, decision records, module boundaries, schema design, review of cross-cutting changes |
| Business Analyst and Technical Writer | Requirements wording, traceability matrix, user and technical documentation, privacy notice draft |
| UI/UX Designer | Design system, wireframes, accessibility guidance, usability checks |
| Android Developer | The Android app: shell, screens, API client, token store, permissions, push client, build variants |
| Backend Developer | The Laravel API, modules, jobs, adapters, scheduler and queue configuration, migrations for owned modules |
| DevOps Engineer | Servers, CI/CD for both projects, backups, monitoring, signing pipeline |
| Data Analyst | [Data and ML deliverables](data-and-ml-responsibilities.md), alert threshold review, air-quality scale, validation bounds, data checks for Nigerian locations, test fixtures |
| AI/ML Engineer | Features, model training and evaluation, uncertainty handling, model versioning, and the optional language layer if adopted |
| QA Engineer | Test plan, device matrix, release and security checklists, release approval |
| Security Engineer | Security review, token and key handling review, threat model upkeep |
| Software Tester | Manual and exploratory testing, defect reports, retests |

If one holder has two roles, such as backend developer and tester, they do not test components they own.

## Component ownership

Every component has one accountable role. Other roles contribute but do not own. If several people hold a role, the Project Lead names the accountable person in the project plan.

| Component | Accountable role | Contributors | Reviewer |
|---|---|---|---|
| Architecture and decision records | System Architect | Project Lead | Project Lead |
| Requirements and acceptance wording | Business Analyst | Project Lead | System Architect |
| Design system and wireframes | UI/UX Designer | Android Developer | Project Lead |
| Android app shell, navigation, shared components, API client | Android Developer | UI/UX Designer | System Architect |
| Android permission flows, push client, notification channels | Android Developer | Backend Developer (registration API) | System Architect |
| Android screens (Home, Briefing, Alerts, My Environment, Settings) | Android Developer | UI/UX Designer | Another Android Developer if available, otherwise System Architect |
| Settings backend (`PreferenceService`, `PrivacyService`, Form Requests) | Backend Developer | Android Developer | System Architect |
| Identity (accounts, tokens, email flows) | Backend Developer | Security Engineer | Security Engineer |
| Location and places source | Backend Developer | Data Analyst (places data) | System Architect |
| Weather module, adapters, jobs | Backend Developer | Data Analyst | System Architect |
| Briefing module and model serving | Backend Developer | AI/ML Engineer, Data Analyst | System Architect |
| Smart Alerts module | Backend Developer | Data Analyst (thresholds) | System Architect |
| Alert advice templates | Data Analyst | Business Analyst, UI/UX Designer | Project Lead |
| Notifications module and `FcmSender` | Backend Developer | Android Developer | System Architect |
| Scheduler, queue and Supervisor configuration | Backend Developer | DevOps Engineer | System Architect |
| Database schema design | System Architect | Backend Developer (module migrations) | Backend Developer |
| API contract | Backend Developer | Android Developer | System Architect |
| Servers, CI/CD, backups, monitoring | DevOps Engineer | Backend Developer | Project Lead |
| Android signing pipeline and release key custody | DevOps Engineer | Project Lead | Security Engineer |
| Test plan, security checklist, release approval | QA Engineer | Software Tester, Security Engineer | Project Lead |
| Labelled dataset and splits | Data Analyst | AI/ML Engineer | AI/ML Engineer |
| User guide, technical documentation, traceability matrix | Business Analyst | All owners | Project Lead |

Implementation decision: infrastructure ownership needs a confirmed holder and capacity (OD-13).

## Handoffs and dependencies

| Handoff | From | To | Artifact | Done when |
|---|---|---|---|---|
| Approved architecture | System Architect | All | This documentation at its approved version (see [Document control](../DOCUMENT-CONTROL.md)) | Project Lead and System Architect approve |
| Design to build | UI/UX Designer | Android Developer | Wireframes and design tokens per screen | The screens are reviewed |
| API contract | Backend Developer | Android Developer | [API specification](../03-technical-specs/api-specification.md) and fixture responses | Fixtures exist for every endpoint |
| Schema | System Architect | Backend Developer | [Database schema](../03-technical-specs/database-schema.md) and migrations | Migrations run on staging |
| Label definitions | Data Analyst, AI/ML Engineer | Backend Developer | Label definitions with sources | Guideline reviewed before labelling |
| Threshold values | Data Analyst | Backend Developer | Defaults and ranges in configuration | Values signed off |
| Provider integration | Backend Developer | Android Developer | Working weather endpoints on staging | Snapshots appear on staging |
| Push client and server | Android Developer, Backend Developer | QA Engineer | Registration and send working on staging devices | Push test cases pass |
| Release candidate | All owners | QA Engineer | Staging build and checklist | Checklist passes |

## Integration

The API contract is owned by the Backend Developer role. The Android Developer role consumes it and raises change requests instead of editing it. The two roles run an integration check on staging at an agreed regular interval. Module owners own their migrations, tests and documentation updates. The System Architect arbitrates boundary disputes.

## Repositories and branching

| Item | Decision |
|---|---|
| Repository layout | One GitHub repository containing `backend/`, `android/` (not yet added), `docs/` and `.github/workflows/`. CI workflows are path-filtered per application (OD-25) |
| Branching | Feature branches, pull requests with review and passing checks, merge to the main branch |
| Deployment trigger | Planned: a merge deploys the backend to staging and a tagged release goes to production on approval. Current CI only checks and deploys nothing. Tag naming for the two applications is open |
| Code review | Every pull request has at least one reviewer who is not the author. Security-sensitive changes (authentication, token handling, permissions, push) also need the Security Engineer |

## Definition of done

A change is done when: it is implemented to the specification, it has tests that pass in CI, it respects module boundaries, it adds no secret or personal data to the repository or logs, documentation and the traceability matrix are updated where behaviour changed, and a reviewer other than the author has approved it.

## Change control

A change to the technology stack, module boundaries, the database schema, the API contract, security controls or the deployment design needs a decision record or a recorded change, approved by the System Architect and reviewed with the Project Lead. Small changes inside a module do not. The record states the reason, the alternatives, the effect on other roles and the documents to update. API changes inside v1 must be additive, because installed apps lag behind the server.
