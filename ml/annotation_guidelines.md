# Annotation guidelines, version 0.1-draft

**Status: draft. Not expert reviewed and not approved. Do not start the pilot until the team resolves the open points (OD-27).**

## How to label

1. Work alone, on your own copy of `labelling_sheet.csv`. Do not discuss rows before both sheets are submitted.
2. For each location-day ask: "Would advising this be useful to a person in this place on this day?" Answer `1` or `0` for every label.
3. Weigh the whole day together (heat, humidity, UV, rain, wind, season, zone). **Do not turn any one number into a cut-off**, and do not look at Smart Alert thresholds while labelling.
4. All values are modelled estimates, not measurements. If a row looks physically wrong, say so in `comment`, leave `review_status` blank at review and report it.
5. Put your ID in `labeller_id` and `0.1-draft` (or the approved version) in `guideline_version`.

## Labels

| Label | Include when | Exclude when | Support |
|---|---|---|---|
| `hydrate` | Warmth, humidity or dry air make extra drinking worth mentioning | A mild day where the advice would be routine noise | H1, N1 |
| `heat_precaution` | Felt heat is likely to strain people: rest, cool places, care for vulnerable people | Warm but ordinary for comfort and activity | H1, H2 |
| `seek_shade` | Time outdoors would be noticeably better out of direct sun (UV or heat) | Little sun exposure concern | U1, H2 |
| `sun_protection` | UV is high enough that covering up, a hat or sunscreen is worth advising | UV low in daylight | U1 (see open point 1) |
| `suitable_clothing` | The day calls for a specific clothing choice, hot (light, loose) or cool (extra layer) | No clothing choice differs from normal | H2; **no cool-weather source yet** |
| `limit_outdoor_activity` | Prolonged or strenuous outdoor activity should be cut back or moved to cooler or drier hours | Precautions alone are enough | H1, H2 |
| `rain_wind_precaution` | Rain or wind could disrupt travel or safety | Trace rain or light wind | N2 |

## Sources

| ID | Source | Supports | Does not support |
|---|---|---|---|
| U1 | WHO, Ultraviolet radiation fact sheet (2022). https://www.who.int/news-room/fact-sheets/detail/ultraviolet-radiation | Shade, clothing and limiting midday sun; protection advised from UV index 3 | Any daily label rule for Nigeria |
| H1 | WHO, Heat and health. https://www.who.int/news-room/fact-sheets/detail/climate-change-heat-and-health | Heat risk, vulnerable and outdoor workers, hydration | A numeric limit for Nigerian conditions |
| H2 | WHO, Heatwaves: how to stay cool. https://www.who.int/news-room/q-a-detail/heatwaves-how-to-stay-cool | Shade, avoiding the hottest hours, less strenuous activity | Cool or harmattan weather |
| N1 | NiMet public advice as reported by BusinessDay (secondary). https://businessday.ng/?p=957184 | Hydration, avoiding peak sun, thunderstorm care | Treat as secondary until a NiMet original is filed |
| N2 | NiMet thunderstorm advice as reported by Legit.ng (secondary). https://www.legit.ng/nigeria/1713381-nimet-sends-important-message-weather-situation-nigeria-warns/ | Strong winds can precede storms; securing loose items | Rainfall or gust limits |

A WMO source has not been reviewed. Source links were found by web search; a team member must read each one before approval.

## Open points to settle before labelling

1. **UV threshold leakage.** WHO advises protection from UV index 3. If annotators apply that literally, `sun_protection` becomes a rule on `uv_max`, is probably positive on most days in Nigeria (unmeasured), and a model adds nothing. Decide: keep as is and accept it, or define the label differently.
2. **Splits proposed, not applied.** `suitable_clothing` mixes hot and cool advice (consider `light_clothing`, `warm_clothing`). `rain_wind_precaution` mixes umbrella advice with wind safety (consider `rain_precaution`, `wind_precaution`). A change after labelling means relabelling, so decide first. The code reads labels from `climora_data/common.py`.
3. `seek_shade` and `sun_protection`, and `heat_precaution` and `hydrate`, may overlap heavily. Check agreement and co-occurrence on a small trial batch.
4. No cool-weather or harmattan source, and no dust or air-quality advice (OD-35).
5. Expert reviewer: none identified.
6. Third reviewer: not named.
