# Diagram 02: Logical layers

Shows the three tiers and the main parts inside each.
Described in [System architecture](../02-architecture/system-architecture.md).

```mermaid
flowchart TB
    subgraph client["Client tier: Android app"]
        ui["UI screens"]
        vm["View models"]
        repo["Repositories"]
        local["Last-response cache and secure token store"]
        netc["API client"]
        fcms["Messaging service"]
    end
    subgraph appt["Application tier: Laravel backend"]
        http["API routes, middleware, controllers"]
        svc["Domain services, model inference and alert evaluation"]
        adp["Integration adapters"]
        bg["Scheduler and queue workers"]
    end
    subgraph datat["Data tier: MySQL"]
        tables["Application tables"]
        cq["Cache and queue tables"]
    end
    ui --> vm
    vm --> repo
    repo --> local
    repo --> netc
    netc -->|"HTTPS"| http
    http --> svc
    bg --> svc
    svc --> adp
    svc --> tables
    svc --> cq
    adp --> ext["Open-Meteo and FCM"]
    ext -->|"push"| fcms
    fcms --> vm
```

**Reading the diagram.** The Android app never reaches the database or an external provider directly. The scheduler and queue workers are a second entry point into the same domain services that serve API requests.
