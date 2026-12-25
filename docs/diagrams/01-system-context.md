# Diagram 01: System context

Shows the Climora Android app, the backend and the external services it depends on.
Described in [System architecture](../02-architecture/system-architecture.md).

```mermaid
flowchart LR
    user["Android user"]
    subgraph phone["Android phone"]
        app["Climora Android app (APK)"]
        fcmclient["FCM client in Google Play services"]
    end
    subgraph server["Backend server (one Linux VPS)"]
        api["Laravel API, scheduler and queue workers"]
        db[("MySQL")]
    end
    om["Open-Meteo APIs"]
    fcm["Firebase Cloud Messaging"]
    mail["Email provider"]
    backup["Off-server backup storage"]
    user --> app
    app -->|"HTTPS JSON, bearer token"| api
    api --> db
    api -->|"weather and air quality"| om
    api -->|"push messages"| fcm
    fcm --> fcmclient
    fcmclient --> app
    api -->|"account email"| mail
    db -->|"encrypted dumps"| backup
```

**Reading the diagram.** The app talks only to the Climora API. The API is the only component that calls Open-Meteo, FCM and the email provider. Push messages reach the app through the FCM client that is part of Google Play services on the phone.
