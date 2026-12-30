# Operational requirements

Background work is mandatory for weather refresh, briefing generation, alert evaluation and push delivery. It runs on two Laravel mechanisms: the scheduler decides what is due, and queue workers do the work.

## Verified facts

Laravel's scheduler needs a single cron entry that runs `schedule:run` every minute, and each run starts the tasks that are due. `withoutOverlapping` prevents a task from starting while its previous run is still going, and `onOneServer` limits a task to one server using a cache lock. Scheduled tasks do not run while the application is in maintenance mode. Laravel's guidance is to avoid timezone-based schedules because of daylight saving changes (documentation for older versions, assumed unchanged in 13). Queue guidance: the retry delay must exceed the longest job timeout, Supervisor keeps workers running, and `queue:monitor` reports a growing backlog. All Climora schedules run in UTC.

## What runs where

| Where | Work |
|---|---|
| During an API request | Reading snapshots, briefings, alerts and the inbox. Validation. Writing preferences, location and push registrations. Building today's briefing if missing (subject to OD-29). Dispatching account deletion |
| Scheduled execution | Deciding what is due and dispatching jobs. Pruning. Heartbeats. Queue monitoring. No provider call and no push happens inside a scheduled task itself |
| Queued job | Every provider call, every alert evaluation, every push, briefing generation, account mail and account deletion |

## Schedule

All times are UTC. Each task that dispatches work uses `withoutOverlapping`.

| Task | Frequency | What it does | Reason |
|---|---|---|---|
| Scheduler heartbeat | Every minute | Writes the current time to a cache key | Lets `/health` detect a missing cron entry |
| `weather:refresh-due` | Every 10 minutes | Dispatches `RefreshCellWeather` for active cells whose newest snapshot is older than 60 minutes, at most 20 per run, skipping cells that exhausted their retries in the last 30 minutes | Hourly data per cell, spread over the hour. A missed run is caught up within 10 minutes. The skip prevents hammering a failing provider |
| `airquality:refresh-due` | Every 30 minutes | Same for cells with opted-in users whose newest air-quality snapshot is older than 6 hours | The source model updates about every 12 hours |
| `briefings:dispatch` | Every 30 minutes | Queues generation for missing or failed briefings per the briefing schedule | Local morning times differ by timezone |
| `notifications:release-held` | Every 15 minutes | Releases unexpired, unsuperseded messages held for quiet hours | A held alert is sent soon after quiet hours end |
| `alerts:expire-stale` | Hourly | Clears episodes with no evaluation for 12 hours | Stops an alert staying active after a long outage |
| Queue heartbeat job | Every 5 minutes | A queued job writes the time to a cache key | Proves workers process jobs |
| `queue:monitor` | Every 5 minutes | Raises an event when a queue exceeds its limit: `push` 50, `alerts` 50, `weather` 100, `default` 200 (ASSUMPTION) | Detects a stuck or overloaded queue |
| `climora:prune` | Daily at 02:00 | Applies the retention periods, clears old forecasts, removes inactive registrations, prunes expired tokens | Off-peak. 03:00 in Lagos |
| `queue:prune-failed` | Daily at 02:30 | Removes failed jobs older than 168 hours | Keeps `failed_jobs` small |
| Registration freshness check | Daily | Deactivates push registrations nearing FCM's inactivity expiry (interval per OD-06) | Avoids sending to expired registrations |

No task runs every minute except the heartbeat, and no user-facing action waits on any of them.

## Queue and worker configuration

| Setting | Value |
|---|---|
| Driver | `database`, on the same MySQL server |
| Queues in priority order | `push`, `alerts`, `weather`, `default` |
| Worker command | `queue:work database` with `--queue=push,alerts,weather,default`, `--sleep=3`, `--max-time=3600` and `--timeout=120` |
| Workers | 2 processes under Supervisor with automatic restart (ASSUMPTION, adjusted by measured backlog) |
| Retry delay (`retry_after`) | 180 seconds. It must stay above the longest job timeout of 120 seconds |
| Graceful stop | Supervisor waits long enough for a running job to finish |
| Deploys | Each deployment runs `queue:restart` |

**Current state.** The only job that exists is the queue heartbeat, dispatched to `default`, so the staging worker runs `--queue=default`. The `push`, `alerts` and `weather` queues above are the design. The change that adds the first job for one of them must also add the queue to `deploy/staging/supervisor.conf`.

## Job policies

Jobs receive identifiers, never whole models or user data, and load fresh data when they run.

| Job | Queue | Tries | Backoff | Timeout | Duplicate prevention | Safe to repeat because |
|---|---|---|---|---|---|---|
| `RefreshCellWeather` | `weather` | 3 | 1, 5, 15 min | 30 s | Unique per cell for 10 minutes | Snapshot rows are unique per cell and observation time |
| `RefreshCellAirQuality` | `weather` | 3 | 1, 5, 15 min | 30 s | Unique per cell for 10 minutes | Same unique key |
| `EvaluateCellAlerts` | `alerts` | 3 | 30 s, 2 min, 5 min | 120 s | Unique per cell and snapshot | Locked state transitions and the dedupe key |
| `GenerateBriefing` | `default` | 3 | 1, 5, 15 min | 30 s | Unique per user and local date | One row per user and date |
| `SendPushNotification` | `push` | Until 30 minutes after creation | 1, 5, 15 min | 30 s | Unique per delivery | Skips deliveries already `accepted` |
| Account mail | `default` | 3 | 1, 5, 15 min | 30 s | none | Resend is throttled and mail is harmless to repeat |
| `DeleteUserData` | `default` | 3 | 1, 5, 15 min | 120 s | Unique per user | Deleting missing rows is harmless |

Two workers can run at once, so every job is safe when repeated or overlapped. Uniqueness uses cache locks, so the cache driver must support locks (UNVERIFIED for the database driver, tested in Phase 2). Database constraints are the final guard: unique snapshot keys, unique dedupe keys, one briefing per user and date, one delivery per notification and registration.

## Monitoring and recovery

| Failure | Detection | Recovery |
|---|---|---|
| Worker process exits | Supervisor restarts it. The queue heartbeat goes stale if it does not return | Automatic. A stale heartbeat makes `/health` report degraded |
| Worker hangs | The job timeout stops it and `retry_after` releases the job | Automatic retry |
| Cron entry missing | Scheduler heartbeat goes stale | Fix the entry. `/health` reports degraded meanwhile |
| Backlog grows | `queue:monitor` event logged at error level | Investigate. Add a worker if load requires |
| Job fails all tries | Row in `failed_jobs`, error logged | Review the cause, fix, then `queue:retry`. Unreviewed rows are pruned after 7 days |
| Server reboots | Cron and Supervisor start at boot. Queued jobs are in MySQL | Automatic |

Alerts caught in an outage are delayed, not lost. A push older than 30 minutes is dropped as no longer useful, while the inbox item remains.

### Health checks

`GET /health` returns 200 when healthy and 503 when degraded, with no detail to the public. Details go to the log.

| Check | Degraded when |
|---|---|
| Database | A trivial query fails |
| Scheduler | The scheduler heartbeat is older than 3 minutes, or dated more than 30 seconds in the future |
| Queue | The queue heartbeat is older than 15 minutes, or dated more than 30 seconds in the future |
| Weather freshness | No active cell has a snapshot newer than 3 hours |

An external uptime monitor polls about every 5 minutes (ASSUMPTION, OD-15) and emails the team.

## Model operations

Each briefing records its model version. Model failures are logged and counted, and the share of each predicted label is reviewed for unexpected change. A previous model version can be restored. Alerting thresholds are set with the acceptance criteria (OD-28).

## Logging

Daily files with 14 day retention, with `integrations` and `security` channels. Logs go to files, not the database. Application errors from the Android app are not collected by the backend in the MVP. A crash reporting tool for the app is an open item (OD-15).

## Performance strategy

| Topic | Approach |
|---|---|
| Indexing and queries | Indexes from [Database schema](../03-technical-specs/database-schema.md#5-indexing-strategy). Eager loading and chunked queries in loops. `EXPLAIN` before adding any index |
| Caching | Snapshots in MySQL serve as the weather cache. Production runs `php artisan optimize` and OPcache. No second cache layer |
| Provider request reduction | One call per active cell and refresh interval, a daily cap and staggering |
| Background work | All heavy work runs in queue jobs |
| Pagination | At most 50 rows per page |
| Android | No polling. Cached last responses make screens appear immediately. Responses are small JSON |
| Queue throughput | Expected volume is a few hundred jobs per hour at pilot scale (for example 200 cells give 200 weather jobs and up to 200 alert jobs per hour). This is checked in the load test |

### Database growth (ASSUMPTION arithmetic)

Figures assume 200 active cells, 1,000 users and about 10 KB of forecast JSON per snapshot. Measured sizes replace these in Phase 8.

| Data | Estimate |
|---|---|
| Weather snapshots | 200 cells times 24 per day times 7 days is 33,600 rows. With the forecast kept on every row that is roughly 330 MB. The prune command clears `forecast` on snapshots older than 24 hours, which brings the total to about 50 MB |
| Notifications | 1,000 users, about 2 per day, 90 days is about 180,000 rows, tens of megabytes |

## Scaling path

Scaling is triggered by measured symptoms, in this order. The design does not plan for very large scale without evidence.

| Step | Trigger | Action |
|---|---|---|
| 1. Vertical | CPU above 70 percent for long periods, or memory pressure | Resize the server |
| 2. Separate database | Database contention, or backup windows hurt the application | Move MySQL to its own host or a managed service |
| 3. Redis | Queue or cache lock contention in MySQL | Move cache and queue to Redis. Horizon becomes optional |
| 4. Separate workers | Workers compete with API requests | Run workers on their own server. The scheduler stays on exactly one server |
| 5. Second API server | A single server is saturated | Add a server behind a load balancer. Scheduled tasks use `onOneServer`. The API is stateless, so no session sharing is needed |
| 6. Split large cells | A cell evaluation job runs near its timeout | Process users in chunk jobs |

The API is stateless because the app uses bearer tokens, so adding servers needs no session sharing. Metrics watched from the first release are response time, queue wait time, failed jobs, database size growth and provider calls per day.
