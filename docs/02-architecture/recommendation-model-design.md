# Recommendation model design

How the recommendation model is proposed to be built and evaluated. Author: Treasure, AI/ML Engineer.

Follows [Recommendation model](recommendation-model.md) and ADR-14 and ADR-16 in [Architecture decisions](architecture-decisions.md).

## Status

| Item | Status |
|---|---|
| Trained multi-label model as the primary recommendation engine (ADR-14) | **Accepted** |
| Model outputs stay in the backend (ADR-16) | **Accepted** |
| Labels, features, algorithms and split design in this document | **Proposed** |
| Model serving, missing inputs, infrastructure, expert reviewer | **Open** |
| Dataset, model, training and evaluation results | **None exist yet** |

## 1. Goal

A supervised multi-label model that chooses the recommendations in the Daily Briefing. It does not forecast weather, write text or control Smart Alerts.

## 2. Proposed labels (OD-27)

`hydrate`, `heat_precaution`, `seek_shade`, `sun_protection`, `suitable_clothing`, `limit_outdoor_activity`, `rain_wind_precaution`

Proposal to discuss: `suitable_clothing` and `rain_wind_precaution` may need splitting, because each covers different advice.

Two annotators label each example independently, using a versioned guideline with cited sources. Agreement is measured. Labels are not produced from fixed weather thresholds.

Each label needs a definition, when it does and does not apply, sources, priority and approved message text.

## 3. Proposed features (OD-28)

- Temperature, feels-like temperature, relative humidity
- UV index, precipitation, precipitation probability, wind speed and gusts
- Climate zone, date or season, time of day if rows are hourly

A feature is used only if it exists both in training data and at prediction time, with the same units and processing. Historical availability of UV and precipitation probability must be confirmed. Raw coordinates and personal data are not inputs.

**Hours behind each daily feature (proposed):** every briefing uses the full local day, 00:00 to 23:59, including a briefing generated late in the day. Temperature, feels-like, rain probability, total rain and gusts use all those hours; UV uses daylight hours. Earlier hours come from the stored weather data and later hours from the forecast. Training rows and labels use the same window. Backend must confirm that earlier hours are available; if they are not, the briefing is partial. Limitation: a late briefing may include advice for conditions that have already passed.

## 4. Data requirements (OD-26)

- Pilot of about 100 location-days across climate zones and seasons, one row per location per day.
- Each row: timestamp, location, features with units, data source and kind (observed or modelled), labels, labeller, guideline version, review status.
- Matching past forecasts for the same days, with how far ahead they were made.
- Coverage, missing values, duplicates, unit errors, unusual readings, disagreements and class balance are reported.
- Synthetic data is never used in validation or test results.
- No training until the labels are reviewed and validated.
- The dataset is versioned. Modelled or reanalysis weather is used only if approved, and is reported separately from observations.

**Disagreements:** agreement is measured on the two independent answers first. The annotators then discuss each disagreement against the guideline. If they still disagree, a third reviewer decides. Original answers are kept in `labels_raw.csv`. Unresolved rows are left out of training and counted.

## 5. Models

- Baseline: Logistic Regression, one classifier per label.
- Main candidate: CatBoost.
- Challenger: LightGBM.

A rule-based comparison may be used offline only. It is not part of the product.

## 6. Training and testing

- Split by time, and hold out some locations.
- Keep the same weather event, including neighbouring places, on one side of a split.
- Fit scaling and filling of missing values on training data only.
- Choose each label's cut-off on validation data.
- Use the test set once, for the final report.

## 7. Evaluation

- Precision, recall and F1 for each label, with macro and micro averages and number of positive examples.
- Results by region and season, and a check of score calibration.
- For safety-related labels, list the missed cases.
- Pass marks are agreed with QA before testing.
- Before release, the evaluation report is reviewed and the model version, dataset version and known limitations are recorded.
- Model versus Smart Alert disagreement: on the same test days, count where a default alert threshold is met but the matching label is not predicted, and the reverse (heat with `heat_precaution`, UV with `sun_protection`, rain and wind with `rain_wind_precaution`). This is evaluation only. Alerts are not used as labels, and the two stay independent.

## 8. Historical weather versus forecasts

Train on historical weather. Test the same days twice, once with historical weather and once with the earlier forecasts, against the same labels. Compare per label and by how far ahead the forecast was made. If scores drop a lot, try training on past forecasts.

## 9. Outputs and failures (ADR-16)

- Scores, confidence values, cut-offs, model version and evaluation results stay in the backend.
- If no label is selected, the briefing says no specific recommendation was produced and this does not mean conditions are safe.
- Missing or incomplete model output is an inference failure: no briefing, a `failed` record, and `503 briefing_unavailable`.
- Missing inputs are never invented. There is no rule-based substitute.
- Stale data: the briefing states the data age. Expired or no usable data: no briefing, `503 weather_unavailable`.
- A partial briefing always shows a notice stating its limitation.

## 10. Fit with the backend architecture

- `BriefingBuilder` prepares the features, calls the `RecommendationModel` interface (feature vector in, per-label scores out), picks labels with per-label score cut-offs and renders approved templates.
- Daily features come from current values and the 48-hour forecast, limited to the user's local day: highest feels-like and lowest temperature, highest daylight UV, highest rain probability, total rain and highest gust. Humidity summary still to be agreed. Training data must be built the same way.
- If the model is unavailable, a failed record is stored, the API returns `503 briefing_unavailable` and the job retries.
- A briefing may be generated inside an app request, so prediction speed affects the serving choice.
- A separate inference service would need a new decision record.

## 11. Development workflow

1. Agree labels and features with Data Analysis.
2. Data Analyst builds the pilot; AI/ML Engineer reviews it.
3. Expand the validated dataset.
4. Fit the baseline, then the other candidates.
5. Tune on validation data and test once.
6. Review the evaluation report before any release. Version the model and dataset so the previous version can be restored.

## 12. Model serving with Laravel 13 (OD-29)

These are options to prototype; none has been tested.

| Option | For | Against |
|---|---|---|
| A. Export to ONNX and run inside Laravel | No extra service | Depends on a PHP ONNX runtime library; not every model or feature type exports |
| B. Separate Python inference service | Same libraries as training | Extra service to deploy and secure; needs a new decision record |
| C. Queued job runs a Python script | Simple to build | Needs Python on the server; slower and harder to monitor |

Proposed: prototype A first, using one classifier per label and numeric encoding of climate zone. If export or PHP inference fails, propose B.

## 13. Risks and uncertainty

| Risk | Response |
|---|---|
| A needed precaution is missed | Report recall and missed cases per label |
| Labels only copy thresholds | Independent labelling with written guidance; measure agreement |
| Too little data or rare labels | Report counts; expand in batches |
| Forecasts differ from observed weather | Test in section 8 |
| Model memorises places | Hold out locations; no raw coordinates |
| Inputs outside the training range | Detect and treat as uncertain (handling open, OD-28) |

A model score is not automatically a probability; calibration is checked.

## 14. Dependencies and open decisions

Depends on validated labelled data, past forecasts, an expert reviewer and backend support for serving.

- Predicting with a missing feature, and any fallback content (OD-30).
- How the model is served behind the Laravel backend (OD-29).
- Where training runs and model files are stored (OD-33).
- Expert reviewer for labels (OD-27).

Not covered by this design: suggested activity times (OD-32) and air-quality advice (OD-35).
