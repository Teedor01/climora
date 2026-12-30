# Diagram 04: Backend component architecture

Shows how routes, jobs and services are layered in the Laravel backend.
Described in [Backend architecture](../02-architecture/backend-architecture.md).

```mermaid
flowchart TB
    subgraph entry["Entry points"]
        routes["API routes"]
        sched["Scheduler"]
        worker["Queue worker"]
    end
    subgraph thin["Thin layer"]
        ctl["API controllers, Form Requests, policies"]
        cmd["Console tasks"]
        jobs["Queued jobs"]
    end
    subgraph mod["Module services"]
        dash["Dashboard"]
        brief["Briefing"]
        alerts["Alerts"]
        env["Environment"]
        settings["Settings"]
    end
    subgraph shared["Shared services"]
        identity["Identity"]
        location["Location"]
        weather["Weather"]
        notif["Notifications"]
    end
    subgraph infra["Data and providers"]
        models["Eloquent models"]
        om["OpenMeteoClient"]
        fcm["FcmSender"]
    end
    routes --> ctl
    sched --> cmd
    worker --> jobs
    ctl --> mod
    cmd --> mod
    jobs --> mod
    mod --> shared
    shared --> models
    brief --> model["RecommendationModel (serving open)"]
    weather --> om
    notif --> fcm
```

**Reading the diagram.** Controllers and jobs hold no business rules. Module services use shared services, all use Eloquent models, and only the Weather and Notifications services reach external providers. The Briefing service obtains predictions through the model interface.
