# Dataset quality report

**Status: NOT COMPLETE. Do not train.**

| Gate | Result | Detail |
|---|---|---|
| At least 5,000 complete reviewed examples | FAIL | 0 |
| Guideline approved (OD-27) | FAIL | not approved |
| Weather checks on all examples | PASS | 0 failures |
| Northern locations covered | FAIL | see coverage report |

## Counts

| Dataset | Rows |
|---|---|
| Weather examples awaiting annotation (data/interim/weather_examples.csv) | 5808 |
| Final reviewed examples (data/processed/dataset.csv) | 0 |
| Excluded location-days (data/interim/exclusions.csv) | 7272 |

## Exclusion reasons

| Reason | Days |
|---|---|
| before 2024-04-26: precipitation probability not archived | 7248 |
| incomplete hourly data: rain_prob_max_pct | 24 |

## Automated checks on weather examples

| Check | Failing rows |
|---|---|
| missing required weather or metadata value | 0 |
| value out of range | 0 |
| minimum temperature above maximum | 0 |
| average humidity above maximum | 0 |
| hourly rain above daily total | 0 |
| month disagrees with date | 0 |
| duplicate location-day | 0 |
| identical weather at two locations on one date | 0 |
| identical weather repeated at one location | 0 |
| no provenance record | 0 |
| response file hash mismatch | 0 |

Labels are blank in weather examples by design.

## Proposed splits (OD-28 open)

| Split | Rows |
|---|---|
| train | 3654 |
| validation | 1044 |
| test | 1026 |
| gap | 84 |

| Location cluster (within 100 km) | Rows |
|---|---|
| abuja | 968 |
| akaka-remo-ogun | 1936 |
| awomukwu-abia | 2904 |

Consecutive days are correlated, so 5,808 rows carry less information than that many independent cases. Never split these rows at random.

## What these data are

Modelled Historical Forecast output (stitched series), not station observations or reanalysis. No forecast issue time or lead time is exposed, so forecast-time skill cannot be tested with these rows.
