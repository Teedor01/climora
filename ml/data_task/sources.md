# Sources and their limitations

## Weather and environmental data

| Source | What it offers | Access and licence | Limitations |
|---|---|---|---|
| [Open-Meteo Historical Forecast](https://open-meteo.com/en/docs/historical-forecast-api) | Hourly modelled weather, archive from 2021 or 2022 depending on model | No key; free tier non-commercial, up to 10,000 calls a day; CC BY 4.0 with attribution | Not station observations; `best_match` model mix can change over time |
| [Open-Meteo Previous Runs](https://open-meteo.com/en/docs/previous-runs-api) | Past forecasts at fixed lead times, mostly from January 2024 | As above | Our probe found no UV or rain probability |
| Open-Meteo Historical Weather (reanalysis) | From 1940 | As above | Different model family from the live forecast; not probed by us |
| [Open-Meteo Air Quality](https://open-meteo.com/en/docs/air-quality-api) | Dust, PM10, PM2.5 from CAMS | As above, plus CAMS attribution | Global domain about 45 km, from August 2022; [published work](https://mdpi.com/2072-4292/17/2/222) reports gaps between CAMS dust estimates and ground measurements |
| [NiMet archive](https://nimet.gov.ng/admin/uploads/NIMET%20DATA%20POLICY-2SUUFhcs-6.pdf) | Station observations (hourly to yearly) | Written or online request and a fee; students need a school letter, approval and ID, and may be charged 30% of the normal rate | **No redistribution without written approval**, so it must not be committed to the repository; use limited to the stated purpose |
| [NiMet WIS2 SYNOP](https://wis2.nimet.gov.ng/oapi/collections/discovery-metadata/items/urn:wmo:md:ng-nimet:surface-based-observations.synop?f=html) | Hourly station reports listed as WMO "core" data | Listing found; download and history **not tested** | May hold only recent data; check before relying on it |

NiMet's Director-General has said Africa has about one eighth of the WMO minimum station density ([NiMet news, October 2026](https://nimet.gov.ng/news?id=236)), so even observed data will be sparse.

## Health and safety references (for labels, not for features)

| ID | Source | Supports | Does not support |
|---|---|---|---|
| U1 | [WHO UV radiation fact sheet](https://www.who.int/news-room/fact-sheets/detail/ultraviolet-radiation)† | Sun protection advice | A Nigerian daily labelling rule |
| U2 | [WHO, The UV index](https://www.who.int/News-Room/Questions-and-Answers/Item/Radiation-the-Ultraviolet-(Uv)-Index) | From UV 3: midday shade, shirt, sunscreen, hat | Differences by skin type in daily advice |
| U3 | [WHO/WMO/UNEP/ICNIRP, Global Solar UV Index guide (2002)](https://www.who.int/publications/i/item/9241590076) | UV exposure categories and messages | Heat, rain or dust |
| H1 | [WHO, Heat and health](https://www.who.int/news-room/fact-sheets/detail/climate-change-heat-and-health)† | Heat risk, vulnerable groups | A numeric limit for Nigeria |
| H2 | [WHO, Heatwaves: how to stay cool](https://www.who.int/news-room/q-a-detail/heatwaves-how-to-stay-cool)† | Shade, avoiding hottest hours, less exertion | Harmattan weather |
| W1 | [WMO/WHO, Heatwaves and Health (WMO-No. 1142, 2015)](https://www.who.int/publications/m/item/heatwaves-and-health--guidance-on-warning-system-development) | Heat thresholds should be set locally | Ready-made thresholds for Nigeria |
| N3 | [NiMet outlook, 29 Nov 2026, via Peoples Gazette](https://gazettengr.com/nimet-warns-nigerians-of-heat-stress-predicts-three-day-sunshine-haze-from-monday/) and [NewsDiary](https://newsdiaryonline.com/nimet-predicts-sunshine-haze-warns-of-heat-stress/) | Hydrate, limit outdoor activity 11 a.m. to 4 p.m., sunscreen, breathable clothing | Numeric definitions (secondary report) |
| N4 | [NiMet dust outlook, Dec 2026, via Peoples Gazette](https://gazettengr.com/nimet-warns-of-nationwide-dust-haze-as-northern-visibility-drops-below-1000m/) | Warm clothes, dust protection, nose mask for people with breathing conditions, careful driving | Particulate limits (secondary report) |
| N2 | [NiMet thunderstorm advice via Legit.ng](https://www.legit.ng/nigeria/1713381-nimet-sends-important-message-weather-situation-nigeria-warns/)† | Storm winds, securing loose items | Rain or gust limits (secondary report) |
| N5 | [NiMet heat advice via The Whistler](https://thewhistler.ng/stay-well-hydrated-wear-sunshades-hats-while-going-out-nimet-warns-nigerians-over-heat-waves/), 6 April 2024 | Hydration, less strenuous activity at midday, shades and hats | Thresholds (secondary report) |
| N6 | [NiMet rain and wind advice via The Guardian Nigeria](https://guardian.ng/?p=2908358), 31 August 2026 | Precautions for strong winds, floods, thunderstorms | Thresholds (secondary report) |
| D1 | [WHO, Sand and dust storms (2025)](https://www.who.int/news-room/fact-sheets/detail/sand-and-dust-storms) | Dust raises particulates and health risk | Specific personal advice or a dust cut-off |
| D2 | [WHO Global Air Quality Guidelines (2021)](https://www.who.int/news-room/q-a-detail/who-global-air-quality-guidelines) | Particulate guideline levels | Daily advice wording |

† Carried over from guideline 0.1 and not re-read for this revision. Every source needs a team member to read it before approval. N-sources should be replaced by NiMet originals.
