# Annotation guidelines, version 0.2-draft

**Status: draft. Not expert reviewed and not approved. Do not start the pilot until the team resolves the open points (OD-27).**

## How to label

1. Work alone, on your own copy of `labelling_sheet.csv`. Do not discuss rows before both sheets are submitted.
2. For each location-day ask: "Would advising this be useful to a person in this place on this day?" Answer `1` or `0` for every label.
3. Weigh the whole day together (heat, humidity, UV, rain, wind, season, zone). **Do not turn any one number into a cut-off**, and do not look at Smart Alert thresholds while labelling.
4. All values are modelled estimates, not measurements. If a row looks physically wrong, say so in `comment`, leave `review_status` blank at review and report it.
5. Put your ID in `labeller_id` and `0.2-draft` (or the approved version) in `guideline_version`.

## Labels

| Label | Include when | Exclude when | Support |
|---|---|---|---|
| `hydrate` | Warmth, humidity or dry air make extra drinking worth mentioning | A mild day where the advice would be routine noise | H1, N1 |
| `heat_precaution` | Felt heat is likely to strain people: rest, cool places, care for vulnerable people | Warm but ordinary for comfort and activity | H1, H2 |
| `seek_shade` | Time outdoors would be noticeably better out of direct sun (UV or heat) | Little sun exposure concern | U1, H2 |
| `sun_protection` | UV is high enough that covering up, a hat or sunscreen is worth advising | UV low in daylight | U1 (see open point 1) |
| `suitable_clothing` | The day calls for a specific clothing choice, hot (light, loose) or cool (extra layer) | No clothing choice differs from normal | N3, N4 (secondary) |
| `limit_outdoor_activity` | Prolonged or strenuous outdoor activity should be cut back or moved to cooler or drier hours | Precautions alone are enough | H1, H2 |
| `rain_wind_precaution` | Rain or wind could disrupt travel or safety | Trace rain or light wind | N2 |

## Sources

Source IDs, what each supports and what it does not: [`data_task/sources.md`](data_task/sources.md).

## Open points to settle before labelling

1. **UV threshold leakage.** WHO advises protection from UV index 3. If annotators apply that literally, `sun_protection` becomes a rule on `uv_max`, is probably positive on most days in Nigeria (measured: 94.7% to 99.3% of days at six locations), and a model adds nothing. Decide: keep as is and accept it, or define the label differently.
2. **Splits proposed, not applied.** `suitable_clothing` mixes hot and cool advice (consider `light_clothing`, `warm_clothing`). `rain_wind_precaution` mixes umbrella advice with wind safety (consider `rain_precaution`, `wind_precaution`). A change after labelling means relabelling, so decide first. The code reads labels from `climora_data/common.py`.
3. `seek_shade` and `sun_protection`, and `heat_precaution` and `hydrate`, may overlap heavily. Check agreement and co-occurrence on a small trial batch.
4. Harmattan sources are secondary reports, and dust has no feature or label yet (OD-35).
5. Expert reviewer: none identified.
6. Third reviewer: not named.
