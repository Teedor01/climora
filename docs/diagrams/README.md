# Diagrams

All diagrams are written in [Mermaid](https://mermaid.js.org/), which GitHub renders directly in Markdown files. Each diagram is a separate file with a short explanation, so it can be linked from the documents that describe it. The diagrams show the Android app and backend architecture only.

| # | Diagram | Described in |
|---|---|---|
| 01 | [System context](01-system-context.md) | [System architecture](../02-architecture/system-architecture.md) |
| 02 | [Logical layers](02-logical-layers.md) | [System architecture](../02-architecture/system-architecture.md) |
| 03 | [Android app architecture](03-android-app-architecture.md) | [Application architecture](../02-architecture/application-architecture.md) |
| 04 | [Backend components](04-backend-components.md) | [Backend architecture](../02-architecture/backend-architecture.md) |
| 05 | [Data model](05-data-model.md) | [Database schema](../03-technical-specs/database-schema.md) |
| 06 | [Weather data flow](06-weather-data-flow.md) | [Integrations](../02-architecture/integrations.md) |
| 07 | [Daily briefing generation flow](07-briefing-generation-flow.md) | [Backend architecture](../02-architecture/backend-architecture.md) |
| 08 | [Alert processing sequence](08-alert-processing-sequence.md) | [Backend architecture](../02-architecture/backend-architecture.md) |
| 09 | [Notification delivery flow](09-notification-delivery-flow.md) | [Notification system](../03-technical-specs/notification-system.md) |
| 10 | [Authentication flow](10-authentication-flow.md) | [Authentication](../03-technical-specs/authentication.md) |
| 11 | [Deployment architecture](11-deployment-architecture.md) | [Deployment](../04-operations/deployment.md) |

## Editing

Edit the Mermaid block in the diagram file, then check that it still matches the document that describes it. A diagram must not contain a component that the written architecture does not define.
