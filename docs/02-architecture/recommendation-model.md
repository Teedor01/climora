# Recommendation model

How Climora produces daily recommendations. The decision record is [ADR-14](architecture-decisions.md#adr-14-trained-machine-learning-model-for-recommendations).

## 1. Status

| Item | Status |
|---|---|
| A trained machine learning model is the primary recommendation engine (ADR-14) | **Accepted** |
| Supervised multi-label classification: several recommendations per scenario | **Accepted** |
| A language model is an optional presentation layer only, and is not needed for the MVP | **Accepted** |
| Smart Alerts remain a separate threshold and forecast based mechanism, with their own guidance (ADR-15) | **Accepted** ([section 9](#9-relationship-with-smart-alerts)) |
| Algorithm, features, label set, dataset, serving, acceptance criteria | **Open** ([section 13](#13-open-decisions)) |
| Dataset, model, training, evaluation results | **None exist yet** |

## 2. Scope

The model decides which recommendations appear in the Daily Briefing. It does not measure or forecast weather and does not write text.

## 3. Formulation

Supervised multi-label classification: one input describes an environmental scenario, and the model scores every recommendation label independently. Several labels can apply at once, for example when temperature, humidity and UV are all high. The team compares at least one simple baseline with any more complex model. A rule-based baseline may be used offline for comparison only; it is not part of the product.

## 4. Inputs (candidates)

| Feature | Note |
|---|---|
| Temperature, relative humidity, apparent ("feels-like") temperature | Apparent temperature is derived from other inputs, so check its added value |
| UV index, precipitation and precipitation probability, wind speed and gusts | Availability in historical data must be confirmed |
| Location | Coarse location cell, region or climate zone. Raw coordinates can let a model memorise places |
| Time of day, date or season | |
| Air quality | Only if it is decided to include it. It is coarse modelled data |

A feature is used only if it is available **both** in the training data and at prediction time, with the same units and processing. No user identity or personal data is a model input.

**Input flow:** provider data, validation ([Data architecture](data-architecture.md)), feature preparation, model, label scores, selection, message templates, stored briefing. The app never runs or sees the raw inputs to the model.

## 5. Labels

Candidate labels, not a final list. Category and priority are fixed per label in configuration (proposed values are confirmed with OD-27):

| Candidate label | Meaning | Category |
|---|---|---|
| `hydrate` | Stay hydrated | Hydration |
| `heat_precaution` | Take precautions against excessive heat | Precaution |
| `seek_shade` | Seek shade | Precaution |
| `sun_protection` | Use sun protection | Precaution |
| `suitable_clothing` | Wear suitable clothing | Clothing |
| `limit_outdoor_activity` | Reduce or avoid prolonged outdoor activity | Outdoor activity |
| `rain_wind_precaution` | Take precautions against rain or strong wind | Precaution |

`suitable_clothing` and `rain_wind_precaution` may need splitting, because each covers different advice.

Each label needs: a definition, when it does and does not apply, supporting sources, priority, and approved message text.

**Assignment (to be decided):** who labels, whether two people label each example independently, how disagreements are resolved, and what expert review is available. Annotators use the source research as guidance and record the sources and guideline version.

> **Main methodological risk.** If labels are produced by applying fixed thresholds to weather values, the model only learns those thresholds and adds nothing over a rule engine. The team must decide where independent judgement or evidence in the labels comes from before building the dataset. Agreement between annotators should be measured.

## 6. Dataset

| Kind of data | What it is | Use |
|---|---|---|
| Real observations | Measurements from identified stations or instruments | Training and evaluation |
| Modelled or reanalysis weather | Provider estimates, not station measurements. Must be labelled as such | Allowed only if approved, and reported separately from observations |
| Sourced labels | Labels assigned by people under a versioned guideline with cited sources | The prediction target |
| Synthetic scenarios | Invented or generated inputs | Software and behaviour tests only. Never presented as real-world data, never in validation or test metrics |

Each row records: timestamp, location, feature values with units, data source and kind, labels, labeller, guideline version and review status. The dataset is versioned.

**Validation:** coverage by Nigerian region and season, missing values, duplicates, unit errors, out-of-range and unusual readings, and class balance. An unusual reading is investigated, not automatically deleted, because extremes matter most here. Class imbalance is expected (some labels may be nearly always or rarely true) and is reported per label.

## 7. Training and evaluation

**Splits.** Training, validation and test sets. Split by time period, and also hold out some locations. Keep nearby hours and neighbouring cells of the same weather event on one side of a split. Fit scaling and imputation on training data only. Check that no feature encodes the label. The test set is used once for the final report.

**Metrics.** Precision, recall and F1-score for **each label**, with macro and micro averages, and the number of positive examples. Also report results by region and season, and check calibration of scores. For safety-related labels, recall and the list of missed cases matter most. Acceptance criteria are set **before** testing.

**Confidence.** A score is not automatically a probability. Per-label decision thresholds (on the model score, not on weather values) are chosen on validation data. How an uncertain prediction is handled (omit, show with a caveat, or show general guidance) is open (OD-28). Inputs outside the training range should be detected and treated as uncertain.

**Infrastructure.** Where training runs, and how datasets and model files are stored and versioned, is open (OD-33). Training does not run on the production request path.

**Release.** A model version is deployed only after its evaluation report is reviewed. Version, dataset version and known limitations are recorded, and the previous version can be restored.

## 8. Safety safeguards (separate from the model)

These are not part of the model's prediction logic.

| Safeguard | Status |
|---|---|
| Reject or null invalid weather values; no briefing from expired data | Accepted |
| Smart Alerts: user-adjustable thresholds, independent of the model | Accepted |
| No message states or implies that conditions are safe because a label was not predicted | Accepted (ADR-16) |
| Informational, not medical, guidance disclaimer | Proposed |
| A minimum-advice override when the model misses a dangerous condition | Open (OD-31). If adopted, it is documented and tested separately and recorded in the stored briefing |

A wrong prediction can create risk, mostly by omitting a needed precaution. That risk is assessed per label before release.

## 9. Relationship with Smart Alerts

| | Daily Briefing | Smart Alerts |
|---|---|---|
| Question | What should I do today? | What is happening or coming, and how should I prepare or respond? |
| Decided by | Trained model | Thresholds, forecast conditions and the alert state machine |
| Advice from | Model labels, rendered with templates | Reviewed alert templates |
| Timing | Once per local day | Through the day as forecasts change |

Alerts never read model output, the model never reads alert rules, and neither suppresses the other. Details, including consistency between them, are in [Smart Alerts](smart-alerts.md).

## 10. Delivery, limitations and failure

The backend prepares features from the stored snapshot, obtains label scores, selects labels, renders approved templates and stores the briefing. The app reads it from `GET /api/v1/briefings/{date}` ([payload](../03-technical-specs/api-specification.md#briefing-payload)). The app runs no model.

**Model outputs stay in the backend (ADR-16).** Scores, probabilities, confidence values, decision thresholds, model version and evaluation results are never sent to the app: not in API responses, the data export, push messages or any user-accessible endpoint.

**A missing recommendation is never an all-clear.**

| Case | Behaviour |
|---|---|
| Valid prediction with no label selected | The briefing carries a notice that no specific recommendation was produced and that this does not mean conditions are safe |
| Missing or incomplete model output | Treated as an inference failure |
| Inference failure | No briefing is produced; a `failed` record is kept; the API returns `503 briefing_unavailable` |
| Invalid or incomplete inputs | Never invented. A partial briefing states the limitation. Whether to predict at all with a missing feature is open (OD-30) |
| Stale data | The briefing states the data age |
| Expired or no usable data | No briefing is produced; the API returns `503 weather_unavailable` |

Whether any fallback content should be offered when the model fails is open (OD-30). There is no rule-based substitute.

Daily summary and limitation notices are system messages, not model outputs. Air quality, when enabled, appears as a notice with the estimate and grid size and no advice (OD-35). Suggested activity times (DB-02) are open (OD-32).

## 11. Optional language layer

Not part of the MVP and off by default. The system is complete without it, using templates.

| Aspect | Rule |
|---|---|
| Purpose | Rephrase or explain structured predictions. It may later support a conversational feature |
| Input | Labels, priorities and template parameters only. No names, email or coordinates |
| Must not | Determine environmental risks, make safety decisions, generate independent safety recommendations, or add, remove, reorder or override predictions |
| Conversation (FUTURE) | Explains existing recommendations. It declines to assess new risks. Whether the layer may ever rephrase alert guidance is part of OD-34 |
| Checks | Numbers must appear in the input parameters. Output that fails a check is discarded |
| Fallback | Template text, whenever the layer is off, slow, unavailable or rejected |
| Execution | Separate queued job; never blocks briefing generation. Template text is always stored |

Number checks do not prove that wording preserves meaning, so an evaluation and safety review is needed before adoption (OD-34).

## 12. Not implemented

Nothing in this document has been built, trained or measured.

## 13. Open decisions

OD-26 to OD-40 in [Architecture decisions](architecture-decisions.md#implementation-decisions).
