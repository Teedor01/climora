# Diagram 11: Deployment architecture

Described in [Deployment](../04-operations/deployment.md).

```mermaid
flowchart LR
    subgraph dev["Development"]
        repo["Git repository and CI"]
    end
    subgraph server["One Linux VPS (production)"]
        nginx["Nginx and PHP-FPM"]
        workers["Supervisor: queue workers"]
        cron["cron: schedule:run every minute"]
        mysql[("MySQL")]
    end
    phone["Android phones"]
    apk["Signed release APK and checksum"]
    om["Open-Meteo"]
    fcm["FCM"]
    mail["Email provider"]
    backup["Off-server backup storage"]
    monitor["Uptime monitor"]
    repo -->|"deploy over SSH after tests pass"| server
    repo -->|"build and sign"| apk
    apk -->|"distribution channel (implementation decision)"| phone
    phone -->|"HTTPS"| nginx
    monitor -->|"GET /health"| nginx
    nginx --> mysql
    workers --> mysql
    cron --> workers
    workers --> om
    workers --> fcm
    nginx --> mail
    mysql --> backup
```

**Reading the diagram.** Everything the backend needs runs on one server. The Android release is built and signed separately and reaches phones through a distribution channel that is still an implementation decision. A staging environment mirrors the production arrangement at smaller scale.
