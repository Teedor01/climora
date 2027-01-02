# Annotation guidelines, version 0.4-draft

**Status: draft. Expert review received and its changes made. Not approved. Annotation that counts toward the dataset starts only after OD-27 is approved and recorded in `annotation_approval.json`.**

## How to label

1. Work alone, on your own sheet. Do not discuss rows before both annotators have submitted the batch.
2. For each location-day ask: "Would advising this be useful to a person in this place on this day?" Answer `1` or `0` for all seven labels.
3. Weigh the whole day together (heat, humidity, UV, rain, wind, season, zone). **Do not turn any one number into a cut-off**, do not use formulas or AI tools to fill labels, and do not look at Smart Alert thresholds.
4. **Do not rely on rain probability alone.** `rain_prob_max_pct` comes from coarser models and is high across the south. Read it with the rainfall amounts, wind and gusts.
5. All values are modelled estimates, not measurements. If a row looks physically wrong, leave its labels blank and explain in `comment`.
6. Do not edit weather columns. Put your registered ID in `labeller_id` and the approved version in `guideline_version`.

## Labels

| Label | Include when | Exclude when | Sources |
|---|---|---|---|
| `hydrate` | Warmth, humidity or dry air make extra drinking worth mentioning | A mild day where the advice would be routine noise | H2, N5 |
| `heat_precaution` | Felt heat is likely to strain people: rest, cool places, care for vulnerable people | Warm but ordinary for comfort and activity | H2, N5 |
| `seek_shade` | Time outdoors would be noticeably better out of direct sun (UV or heat) | Little sun exposure concern | H2, U2, N5 |
| `sun_protection` | A UV-protection message (covering clothing, hat, sunglasses, sunscreen) is worth giving for ordinary time outdoors. Judge it separately from `seek_shade` | UV is low through the daylight hours | U2, U1 (see note 1) |
| `suitable_clothing` | The day calls for a specific clothing choice, hot (light, loose) or cool (extra layer) | No clothing choice differs from normal | H2 (hot), N4 (warm) |
| `limit_outdoor_activity` | Prolonged or strenuous outdoor activity should be cut back or moved to cooler hours | Precautions alone are enough | H2, N5 |
| `rain_wind_precaution` | Rain or wind could disrupt travel or safety | Trace rain or light wind | N5, N6 |

## Sources

IDs match [`data_task/sources.md`](data_task/sources.md).

| ID | Source | Supports | Does not support |
|---|---|---|---|
| H2 | [WHO, Heatwaves: how to stay cool](https://www.who.int/news-room/q-a-detail/heatwaves-how-to-stay-cool), 11 October 2024 | Drinking water, shade, light loose clothing, avoiding strenuous activity in the hottest hours | Any Nigerian threshold |
| U2 | [WHO, The ultraviolet (UV) index](https://www.who.int/News-Room/Questions-and-Answers/Item/Radiation-the-Ultraviolet-(Uv)-Index) | Protection advice by UV index, from 3 upward | Labelling by formula |
| U1 | [WHO, Ultraviolet radiation](https://www.who.int/news-room/fact-sheets/detail/ultraviolet-radiation) | Clothing, shade, sunglasses, sunscreen | As U2 |
| N4 | [NiMet dust outlook as reported by Peoples Gazette](https://gazettengr.com/nimet-warns-of-nationwide-dust-haze-as-northern-visibility-drops-below-1000m/), December 2026 (secondary) | Warm clothes during harmattan dust haze | Temperature thresholds |
| N5 | [NiMet heat advice as reported by The Whistler](https://thewhistler.ng/stay-well-hydrated-wear-sunshades-hats-while-going-out-nimet-warns-nigerians-over-heat-waves/), 6 April 2024 (secondary) | Hydration, less strenuous activity 12:00 to 16:00, shades and hats, wind before thunderstorms | Thresholds |
| N6 | [NiMet rain and wind advice as reported by The Guardian Nigeria](https://guardian.ng/?p=2908358), 31 August 2026 (secondary) | Precautions for strong winds, floods, thunderstorms | Thresholds |

Secondary sources should be replaced by NiMet originals when available.

## Review decisions and checks (OD-27)

1. **`sun_protection` is kept.** Judge the whole day. Check on `batch_000` whether it is almost always 1, since it would then tell the model little.
2. **All seven labels are kept,** with clothing and rain/wind combined for version one. Splitting them later means relabelling.
3. Check overlap between `seek_shade` and `sun_protection`, and between `heat_precaution` and `hydrate`, on `batch_000`.
4. **Climate zone** (Köppen-Geiger, Rubel et al. 2017) stays proposed, not approved.
5. Third reviewer: Daniel Eniefiok Luke (`REV-001`). Dust has no feature or label (OD-35).
6. **Expert reviewer:** Imo-owo Treasure Aloysius (ROLE), reviewed on 2026-12-31.