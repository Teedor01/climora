# Diagram 06: Weather data flow

Shows that only a background job calls the weather provider.
Described in [Integrations](../02-architecture/integrations.md) and [Data architecture](../02-architecture/data-architecture.md).

```mermaid
flowchart TB
    subgraph background["Background path"]
        sched["Scheduler: list active cells that are due"]
        job["Refresh job: one per cell"]
        client["OpenMeteoClient: one attempt with timeout"]
        validate["Validate and normalise"]
        store[("weather_snapshots")]
        event["Event: WeatherSnapshotRefreshed"]
    end
    subgraph request["API request path"]
        req["API request from the app"]
        wsvc["WeatherService: read latest snapshot"]
        resp["Response with data, age and state"]
    end
    sched --> job
    job --> client
    client --> validate
    validate --> store
    store --> event
    client -.->|"error or timeout: retry with backoff, keep last snapshot"| job
    req --> wsvc
    store --> wsvc
    wsvc --> resp
```

**Reading the diagram.** The background path refreshes each active cell about once an hour. A failure retries and leaves the previous snapshot in use. API requests only read stored snapshots, so provider usage does not depend on how often users open the app.
