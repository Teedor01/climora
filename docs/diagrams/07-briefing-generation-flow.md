# Diagram 07: Daily briefing generation flow

Described in [Backend architecture](../02-architecture/backend-architecture.md).

```mermaid
flowchart TB
    trigger["Trigger: scheduled task, or first request of the day"]
    load["Load latest snapshot, preferences and location timezone"]
    check{"Usable snapshot?"}
    empty["No briefing stored: empty state"]
    derive["Derive conditions: ConditionDeriver"]
    eval["Evaluate rules, skip rules lacking inputs"]
    rank["Rank by priority, then category"]
    store[("daily_briefings row for the local day")]
    show["Returned by the API and shown in the app"]
    trigger --> load
    load --> check
    check -->|"no"| empty
    check -->|"yes, fresh or stale"| derive
    derive --> eval
    eval --> rank
    rank --> store
    store --> show
```

**Reading the diagram.** A briefing is built only from a stored snapshot. If no usable snapshot exists, nothing is stored and the app shows an empty state.
