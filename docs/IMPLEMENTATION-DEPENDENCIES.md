# Implementation dependencies

The architecture is approved. These items are verified or selected during delivery. Owners and timing are in [Implementation decisions](02-architecture/architecture-decisions.md#implementation-decisions).

| Dependency | Reference |
|---|---|
| Firebase registration, request format, limits and priority behaviour | OD-06 |
| Laravel 13 package and MySQL compatibility; PHP version | OD-07, OD-08 |
| Database-driver cache lock support | ADR-07 |
| Open-Meteo non-commercial eligibility and accuracy for Nigerian locations | OD-05 |
| Minimum SDK, device coverage, Google Play services | OD-18 |
| Hosting, domain, email provider, places source | OD-01 to OD-04 |
| Review of display bands and alert thresholds against authoritative sources | OD-10 |
| Training data, labels, model design, serving, infrastructure, failure handling, safeguards, activity times, air-quality advice | OD-26 to OD-33, OD-35 |
| Optional language layer (future enhancement, not an MVP dependency) | OD-34 |
| Alert trigger values, timing, combining, briefing alignment and advice templates | OD-36 to OD-40 |
| Privacy and legal obligations; retention periods | OD-11, OD-12 |
| APK distribution channel and signing key custody | OD-19, OD-21 |
| Token lifetime, verification mechanism, cache behaviour | OD-16, OD-20, OD-24 |
| Fixed-interval hydration reminder: not specified. Condition-based hydration advice is covered by Smart Alerts | [Product overview](01-product/product-overview.md#solutions) |
