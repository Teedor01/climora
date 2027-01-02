# Annotation guidelines, version 0.3-draft

**Status: draft. Not expert reviewed and not approved. Annotation that counts toward the dataset starts only after OD-27 is approved and recorded in `annotation_approval.json`.**

## How to label

1. Work alone, on your own sheet. Do not discuss rows before both annotators have submitted the batch.
2. For each location-day ask: "Would advising this be useful to a person in this place on this day?" Answer `1` or `0` for all seven labels.
3. Weigh the whole day together (heat, humidity, UV, rain, wind, season, zone). **Do not turn any one number into a cut-off**, do not use formulas or AI tools to fill labels, and do not look at Smart Alert thresholds.
4. All values are modelled estimates, not measurements. If a row looks physically wrong, leave its labels blank and explain in `comment`.
5. Do not edit weather columns. Put your registered ID in `labeller_id` and the approved version in `guideline_version`.

## Labels

| Label | Include when | Exclude when | Sources |
|---|---|---|---|
| `hydrate` | Warmth, humidity or dry air make extra drinking worth mentioning | A mild day where the advice would be routine noise | S1, S4 |
| `heat_precaution` | Felt heat is likely to strain people: rest, cool places, care for vulnerable people | Warm but ordinary for comfort and activity | S1, S4 |
| `seek_shade` | Time outdoors would be noticeably better out of direct sun (UV or heat) | Little sun exposure concern | S1, S2, S4 |
| `sun_protection` | A UV-protection message (covering clothing, hat, sunglasses, sunscreen) is worth giving for ordinary time outdoors. Judge it separately from `seek_shade` | UV is low through the daylight hours | S2, S3 (see open point 1) |
| `suitable_clothing` | The day calls for a specific clothing choice, hot (light, loose) or cool (extra layer) | No clothing choice differs from normal | S1 (hot only; see gap below) |
| `limit_outdoor_activity` | Prolonged or strenuous outdoor activity should be cut back or moved to cooler hours | Precautions alone are enough | S1, S4 |
| `rain_wind_precaution` | Rain or wind could disrupt travel or safety | Trace rain or light wind | S4, S5 |

## Sources

| ID | Source | Supports | Does not support |
|---|---|---|---|
| S1 | [WHO, Heatwaves: how to stay cool](https://www.who.int/news-room/q-a-detail/heatwaves-how-to-stay-cool), 11 October 2024 | Drinking water, shade, light loose clothing, avoiding strenuous activity in the hottest hours | Any Nigerian threshold |
| S2 | [WHO, The ultraviolet (UV) index](https://www.who.int/news-room/questions-and-answers/item/radiation-the-ultraviolet-%28UV%29-index) | Protection advice by UV index, from 3 upward | Labelling by formula |
| S3 | [WHO, Ultraviolet radiation](https://www.who.int/news-room/fact-sheets/detail/ultraviolet-radiation) | Clothing, shade, sunglasses, sunscreen | As S2 |
| S4 | [NiMet heat advice as reported by The Whistler](https://thewhistler.ng/stay-well-hydrated-wear-sunshades-hats-while-going-out-nimet-warns-nigerians-over-heat-waves/), 6 April 2024 (secondary) | Hydration, less strenuous activity 12:00 to 16:00, shades and hats, wind before thunderstorms | Thresholds |
| S5 | [NiMet rain and wind advice as reported by The Guardian Nigeria](https://guardian.ng/?p=2908358), 31 August 2026 (secondary) | Precautions for strong winds, floods, thunderstorms | Thresholds |

S2 and S3 are carried over from the OD-27 proposal and were not re-opened while preparing this version. **Gap:** no source has been confirmed for advising warmer clothing on cool harmattan mornings. An expert reviewer should supply one or remove that half of the definition.

Earlier drafts cited IDs H1, H2, U1 and N1 to N4 in `data_task/sources.md`, which is not in the repository.

## Open points to settle before labelling (OD-27)

1. **`sun_protection`.** WHO advises protection from UV index 3, so literal application makes the label a copy of `uv_max`. The earlier memo preferred moving it out of the model into a fixed safety message, but the dataset brief now requires all seven labels. Proposed: keep it as a label, have annotators judge the whole day, and report its prevalence and any threshold separation. Needs the decision owners' approval.
2. **Splits.** `suitable_clothing` and `rain_wind_precaution` each mix two kinds of advice. Changing them later means relabelling.
3. `seek_shade`/`sun_protection` and `heat_precaution`/`hydrate` may overlap. Check this on the calibration batch.
4. **Climate zone.** The data uses Köppen-Geiger codes (Rubel et al. 2017). Confirm that this is the intended meaning of `climate_zone`.
5. No expert reviewer or third reviewer is named. Dust has no feature or label (OD-35).
