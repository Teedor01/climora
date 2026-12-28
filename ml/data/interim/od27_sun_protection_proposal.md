# OD-27 decision memo — `sun_protection`

**Status: proposal only; approval required.** No approved label or guideline change is claimed.

WHO recommends sun protection when UVI is 3 or above. In Nigeria, the existing draft guideline reports that historical UV data at several locations commonly exceeds this level. If annotators simply apply UVI >= 3, the label becomes a deterministic transform of `uv_max`, which would make the model learn a rule rather than independent recommendation judgement.

Proposed meaning: a day-specific message that UV exposure makes protection of skin and eyes useful for ordinary outdoor exposure. Keep it conceptually distinct from `seek_shade`, which is a specific action rather than the broader protection message. Do not infer personal skin type, occupation or exposure duration.

Decision owners should explicitly choose whether:
1. Universal UVI-based protection remains a separate safety/policy message outside the ML targets (recommended separation); or
2. `sun_protection` remains an ML target and the team accepts potentially very high prevalence and limited model value; or
3. Additional exposure-context features are approved and collected before attempting a contextual ML label.

No fixed UVI threshold should be applied by annotators to manufacture ground truth. Until OD-27 is resolved, keep label columns blank and do not start formal annotation.

Evidence:
- WHO UV Index Q&A: https://www.who.int/news-room/questions-and-answers/item/radiation-the-ultraviolet-%28UV%29-index
- WHO UV radiation fact sheet: https://www.who.int/news-room/fact-sheets/detail/ultraviolet-radiation
