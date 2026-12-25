# Diagram 09: Notification delivery flow (Android)

Described in [Notification system](../03-technical-specs/notification-system.md).

```mermaid
flowchart TB
    subgraph reg["Registration, per app installation"]
        r1["User taps Enable notifications"]
        r2["Android permission prompt (API 33 and higher)"]
        r3["App obtains the FCM registration"]
        r4["PUT /api/v1/push-registration"]
        r5[("push_registrations row")]
    end
    subgraph del["Delivery, per notification"]
        d1[("Inbox item stored")]
        d2["Push job: one per registration"]
        d3["FcmSender: FCM HTTP v1 request"]
        d4["FCM to the phone"]
        d5["Messaging service receives data message"]
        d6["App builds the notification on its channel"]
        d7["Tap opens the Alerts screen"]
        fail["Failure handling: retry, or deactivate an invalid registration"]
    end
    r1 --> r2
    r2 --> r3
    r3 --> r4
    r4 --> r5
    d1 --> d2
    r5 --> d2
    d2 --> d3
    d3 --> d4
    d4 --> d5
    d5 --> d6
    d6 --> d7
    d3 -.->|"error"| fail
```

**Reading the diagram.** Registration happens once per installation and again whenever the registration changes. Delivery starts only after the inbox item is stored. Errors from FCM follow the failure path.
