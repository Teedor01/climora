# Smart Alerts

Proactive, time-aware alerts that tell the user what is happening or expected and what to do about it. Decision record: [ADR-15](architecture-decisions.md#adr-15-proactive-and-actionable-smart-alerts). Values marked open are not yet decided; nothing here is implemented.

## 1. Separate from the recommendation model

Smart Alerts are not the [trained recommendation model](recommendation-model.md). Thresholds and forecast conditions decide **when** to alert. Reviewed message templates decide **what guidance** accompanies it. These templates are used only for alerts and never select Daily Briefing recommendations. Alerts never read model output.

## 2. Two responsibilities

| Responsibility | Component | Does |
|---|---|---|
| Detection | `AlertEvaluator` and `AlertStateMachine` | Compare current and forecast values with each user's rules; track episodes |
| Messaging | `AlertComposer` | Build the title and guidance from templates, using condition, phase, time of day, urgency, forecast timing and certainty |

`NotificationPolicy` then decides whether and when to push.

## 3. What is evaluated

| Item | Rule |
|---|---|
| Data | The same validated cell snapshot the Daily Briefing uses: current values and the hourly forecast |
| Horizon | Now, the coming hours, and the rest of the user's local day |
| Conditions | `heat`, `uv`, `humidity`, `rain`, `strong_wind` |
| When | Each time a fresh snapshot is stored (hourly), using the user's local time |

| Level | Purpose | Trigger |
|---|---|---|
| `info` | Preventive advice before a condition becomes dangerous | Forecast or current values at a lower level than warning. Values open (OD-36) |
| `warning`, `critical` | Safety-relevant conditions | User-adjustable thresholds ([defaults](backend-architecture.md#default-rules-and-user-bounds)) |

## 4. Phases and time of day

| Phase | When | Purpose | Example intent |
|---|---|---|---|
| `prepare` | A condition is forecast for later today, typically sent in the morning | Help the user plan | Light clothing and carrying water before a hot afternoon; an umbrella before expected rain |
| `act` | The condition is present or about to start | Help the user respond | Drink water, rest somewhere cool, avoid strenuous activity |

Delivery windows and daily limits are open (OD-37). Advice must suit the time it is **delivered**: for example no sun protection advice after dark, and no "this morning" wording in a held message released at noon.

Illustrative messages, shown only when the data supports them:

- Morning: "It is expected to be hot today, especially this afternoon. Wear light, breathable clothing and consider carrying water."
- Morning: "Rain is likely later today. Carry an umbrella or raincoat if you go out, and allow for it in your journey."
- Afternoon: "It is very hot now. Drink water, take a break somewhere cool and avoid strenuous outdoor activity if possible."

| Condition | Guidance covers |
|---|---|
| Heat | Clothing, hydration, rest somewhere cool, limiting strenuous activity |
| UV | Sun protection, sunglasses, covering clothing, shade |
| Humidity | Breathable clothing, hydration, less strenuous activity |
| Rain | Umbrella or raincoat, journey planning |
| Strong wind | Care outdoors, securing loose items |

The wording and its reviewer are open (OD-40).

## 5. Uncertainty and limits

- Forecasts are worded as expected, likely or possible, never as certain. Probability bands for each word are open (OD-36).
- A message uses only values present in the snapshot, and only advice in the reviewed templates for that condition.
- New alerts are generated only from fresh data. While data is stale or expired, alerting is paused and the app says so.
- **No alert does not mean conditions are safe.** No screen or message says or implies it.

## 6. Repetition, change and replacement

| Case | Behaviour |
|---|---|
| Conditions unchanged | No new message |
| One `prepare` message | At most one per condition per local day unless there is a material change |
| Condition arrives as forecast | An `act` message when it is present or imminent, subject to cooldown |
| Material change (timing, level or certainty) | A new message supersedes the earlier one: the old inbox item is marked superseded and the phone notification is replaced. What counts as material is open (OD-36) |
| Condition no longer expected | The earlier item is marked superseded. Whether to push a notice is open (OD-37). It never states that conditions are safe |
| Several conditions at once | Whether to combine them in one message is open (OD-38) |
| Higher level active | Lower-level messages for the same condition are not sent |

## 7. Preferences, quiet hours and cooldown

Push settings, minimum severity, quiet hours and cooldowns apply to every phase. The default minimum severity is `info`, so preventive alerts are not filtered out; users can raise it. A message held for quiet hours is sent only if it has not expired or been superseded, and is re-composed for the time of delivery. The inbox always keeps the item.

## 8. Consistency with the Daily Briefing

Both use the same snapshot. Templates for alerts and briefing labels are reviewed together so their wording does not conflict. An alert may be newer than the morning briefing; it shows its update time, which is the reason for any difference. Neither suppresses or edits the other. Disagreements are measured in evaluation. Whether a material change should also regenerate the briefing is open (OD-39).
