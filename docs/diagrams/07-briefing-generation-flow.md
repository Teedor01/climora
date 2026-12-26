# Diagram 07: Daily briefing generation flow

Described in [Recommendation model](../02-architecture/recommendation-model.md). 

```mermaid
flowchart TB
    trigger["Trigger: scheduled task, or first request of the day"]
    load["Load latest snapshot, preferences and location timezone"]
    check{"Usable snapshot?"}
    empty["Failed record: 503 weather_unavailable"]
    derive["Validate and prepare features"]
    eval["Trained model scores each label"]
    rank["Select labels and render templates"]
    store[("daily_briefings row for the local day")]
    show["API returns user-facing items only, never scores"]
    trigger --> load
    load --> check
    check -->|"no"| empty
    check -->|"yes, fresh or stale"| derive
    derive --> eval
    eval -->|"failure or incomplete output"| fail["Failed record: 503 briefing_unavailable"]
    eval --> rank
    rank --> store
    store --> show
    store -.->|"optional, not in MVP"| llm["Language layer rephrases, template is fallback"]
    llm -.-> show
```

**Reading the diagram.** A briefing is built only from a stored snapshot. If no usable snapshot exists or the model fails, a failure is recorded and reported as such. Scores stay in the backend.
