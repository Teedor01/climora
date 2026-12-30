# Candidate recommendation labels

Source IDs are in [`sources.md`](sources.md). Each label is judged per location-day, several can apply, and "0" never means conditions are safe. Priority is left to the team.

| Label | Definition | Include when | Exclude when | Support | Strength of support |
|---|---|---|---|---|---|
| `hydrate` | Drink water regularly | Heat, humidity or dry air make it worth saying today | Advice would be routine noise | N3, H1 | Good |
| `heat_precaution` | Rest, use cool places, check on vulnerable people | Felt heat is likely to strain people | Warm but ordinary | H1, H2, W1, N3 | Good for advice; none for a cut-off |
| `seek_shade` | Stay out of direct sun at peak hours | Shade would noticeably help (UV or heat) | Little sun concern | U2, H2 | Good |
| `sun_protection` | Cover up, hat, sunscreen | UV makes protection worth advising | Low daylight UV | U1, U2, U3 | Good, but see issue 1 |
| `suitable_clothing` | Choose clothing for the day | Light clothing for heat, or a warm layer for cool harmattan hours | No different choice from normal | N3 (light), N4 (warm) | Secondary only |
| `limit_outdoor_activity` | Reduce or move strenuous or long outdoor activity | Precautions alone are not enough | Precautions are enough | H2, N3 | Good |
| `rain_wind_precaution` | Prepare for rain or strong wind | Travel or safety could be disrupted | Trace rain, light wind | N2 | Weak, secondary only |

## Proposed changes (need a team decision before any labelling)

1. **`sun_protection` is close to constant.** UV max was 3 or more on 94.7% to 99.3% of days at all six probed locations. Following WHO literally, a model would predict "1" almost always. Options: show it as fixed daily guidance outside the model (recommended), or define the label around very high UV or long exposure and accept that it moves towards a threshold rule.
2. **Add `dust_precaution`** (mask, limit exposure, extra care for asthma, care when driving). Support: N4, D1. Requires the air-quality variables. The current features cannot show dust.
3. **Split `suitable_clothing`** into `light_clothing` and `warm_clothing`.
4. **Split `rain_wind_precaution`** into `rain_precaution` and `wind_precaution`.

The code still uses the original seven labels (`climora_data/common.py`). Change it only after the team decides.
