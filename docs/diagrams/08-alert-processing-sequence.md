# Diagram 08: Alert processing sequence

Shows the five separate steps: detect, create, decide, send, record.
Described in [Backend architecture](../02-architecture/backend-architecture.md) and [Notification system](../03-technical-specs/notification-system.md).

```mermaid
sequenceDiagram
    autonumber
    participant S as Scheduler
    participant W as Weather job
    participant A as Alert job
    participant P as State and policy
    participant N as Notification service
    participant J as Push job
    participant F as FCM
    participant D as Android app
    S->>W: refresh cell
    W->>A: snapshot stored (event)
    Note over A: Detect: current and forecast metrics
    A->>P: compare with each user rule
    Note over P: upcoming or active, material change, cooldown
    P->>N: alert with phase
    Note over N: AlertComposer writes time-appropriate guidance
    Note over N: inbox item written first
    N->>P: push eligible?
    P-->>N: yes, no or held
    N->>J: queue delivery
    J->>F: send message
    F-->>J: accepted or error
    J-->>N: record result
    F->>D: deliver data message
    Note over D: app shows the notification
```

**Reading the diagram.** Detection runs once per cell, creation and the decision run per user and rule, and sending and recording run per device. The inbox item exists before any push is attempted, so a failed push never removes history.
