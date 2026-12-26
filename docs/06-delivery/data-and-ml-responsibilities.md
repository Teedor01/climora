# Data analysis and ML responsibilities

Supports the [Recommendation model](../02-architecture/recommendation-model.md). None of these deliverables exists yet.

## Data analysis team

| Work | What it covers |
|---|---|
| Weather data research | Identify relevant variables and reliable sources, including historical coverage, licence terms and whether data is observed or modelled |
| Scientific reference research | Research credible environmental and health sources, including WHO, WMO and NiMet. References support label definitions and help validate outputs. They are not a hand-coded recommendation engine |
| Dataset development | Build structured, labelled examples connecting environmental conditions to recommendations |
| Nigerian data validation | Check quality, coverage, missing values and unusual readings across Nigerian locations |
| Training and evaluation dataset | Prepare training, validation and testing sets with documented labels and expected outputs |

The team also covers alert thresholds, preventive trigger values (OD-36), alert advice templates with their sources (OD-40), air-quality scale and validation bounds.

## Required deliverables

| Deliverable | Done when |
|---|---|
| Weather data dictionary | Every variable has a definition, unit, source, data kind and valid range |
| Environmental reference research | Each source is cited with what it does and does not support |
| Recommendation label definitions and supporting sources | Every label has a definition, inclusion and exclusion guidance, and sources |
| Nigerian weather data validation report | Coverage, gaps, unusual readings and limitations are stated by region and season |
| Structured labelled dataset | Versioned, with provenance and review status on every row |
| Training, validation and testing datasets | Split method documented and checked for leakage |
| Dataset documentation and known limitations | Collection, labelling, class balance, gaps and permitted use are recorded |

## AI/ML Engineer

Feature definitions, baseline and model training, evaluation report, per-label decision thresholds, uncertainty handling, model versioning and, with the Backend Developer, serving.

A language layer, if adopted later (OD-34), is owned by the AI/ML Engineer and cannot change predictions.

## Shared

Labelling guidelines and label review (Data analysis team and AI/ML Engineer; expert reviewer to be identified). Safety review of missed recommendations (with QA Engineer).
