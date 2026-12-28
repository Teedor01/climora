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


## OD-27 proposal: `sun_protection` (NOT APPROVED)

**Decision status: open.** This section is a proposal for the decision owners, not an approved change. Do not treat the text below as authorization to begin formal annotation.

### Meaning

`sun_protection` means that expected daylight UV exposure makes a practical sun-protection message useful for a person spending time outdoors that day. The advice concerns protection of skin and eyes (for example, shade, covering clothing, a hat and suitable sunglasses; sunscreen for skin that remains exposed). It is distinct from `seek_shade`: shade is one specific action; sun protection is the broader UV-protection message.

### Inclusion proposal

Annotators should consider the complete local-day UV profile, not just a single peak number, and decide whether the day warrants a clear UV-protection reminder for ordinary outdoor exposure. WHO public guidance recommends protection at UVI 3 and above and gives progressively stronger advice for UVI 3–7 and 8+. This is evidence for the health rationale, not permission to generate labels mechanically from `uv_max`.

### Exclusion proposal

- The UV profile is low throughout daylight and ordinary conditions do not warrant a protection reminder.
- The only evidence is an isolated missing or implausible UV value; mark the row for data review instead.
- Do not infer a person's skin type, occupation, time outdoors, medical history or personal vulnerability; these are not dataset inputs.
- Do not label `sun_protection` solely because `seek_shade` is positive, or vice versa. Record each independently.

### Ambiguous cases

If the daily maximum is high but the rest of the daylight profile is materially lower, or if modelled UV appears implausible, record uncertainty in `comment` and request review rather than applying a private cut-off. Annotators must not discuss examples before both independent submissions are locked.

### Leakage risk and decision required

The WHO UVI 3+ recommendation is a clear public-health action threshold. If `sun_protection` is labelled by applying that threshold, the target is effectively a deterministic transform of `uv_max`; a supervised model would merely learn the rule. The decision owners should explicitly choose one of these approaches:

1. Keep universal UVI-based protection as a separate safety/policy message outside the ML label targets; or
2. Retain `sun_protection` as an ML target and accept that it may be highly prevalent and add little predictive value, with this limitation measured and reported; or
3. Define a defensible, non-threshold label using additional exposure-context features, which are not currently in this dataset, before annotation.

**Recommendation for OD-27 review:** option 1 is the cleanest separation of public-health guidance from learned recommendations. This is a recommendation only; OD-27 remains open until approved by the designated owners.

### Supporting evidence

- WHO, *Radiation: The ultraviolet (UV) index* (20 June 2022): UVI measures UV intensity; protection is recommended from UVI 3, with action guidance for 3–7 and 8+. https://www.who.int/news-room/questions-and-answers/item/radiation-the-ultraviolet-%28UV%29-index
- WHO, *Ultraviolet radiation* (21 June 2022): recommends sun protection at UVI 3 and above and describes clothing, shade, sunglasses and sunscreen as protective measures. https://www.who.int/news-room/fact-sheets/detail/ultraviolet-radiation

These sources support the health rationale and action guidance. They do not validate a Nigerian-specific classifier, a model threshold, or a particular label prevalence.
