# Historical weather data availability, Nigerian locations

Based on responses saved by `python -m climora_data.probe` (run 28 December 2026). No new requests were made for this note.

## By variable (Historical Forecast)

| Variable | Earliest complete day | Worst blank % since first value |
|---|---|---|
| Temperature, apparent temperature, humidity, precipitation, wind, gusts | 1 January 2021 (start of the requested window) | 0.0 |
| UV index | 24 March 2021 | 0.0 |
| Precipitation probability | 26 April 2024 | 0.3 |

So all nine variables together are available from **26 April 2024**, the start date in `config.json`.

## By location

| Location | Zone | Saved history |
|---|---|---|
| Abuja, Akaka-Remo, Awomukwu, Lagos, Mkpanak, Okopedi | Aw / Am | 975 days, 970 complete |
| Port Harcourt, Sokoto, Ugwuoba, Uyo | Am / BSh / Aw / Am | **Not fully saved; still to be checked** |

## Seasonal picture (six locations)

| Location | Daily max temp, Nov-Mar / Apr-Oct (°C) | Mean humidity (%) | Daily rain (mm) | Days with UV max 3+ | Days with UV max 8+ |
|---|---|---|---|---|---|
| Abuja | 34.9 / 29.6 | 34.7 / 79.9 | 0.1 / 4.4 | 98.4% | 27.2% |
| Akaka-Remo | 32.9 / 29.5 | 78.9 / 87.2 | 1.1 / 5.8 | 99.3% | 21.4% |
| Awomukwu | 33.1 / 29.9 | 75.6 / 88.6 | 1.3 / 8.7 | 96.3% | 38.8% |
| Lagos | 31.7 / 29.2 | 80.4 / 83.6 | 1.9 / 6.1 | 98.5% | 25.9% |
| Mkpanak | 30.4 / 28.2 | 81.3 / 87.4 | 3.8 / 11.3 | 94.7% | 27.7% |
| Okopedi | 31.7 / 28.9 | 82.5 / 89.3 | 3.3 / 11.2 | 96.2% | 25.2% |

Paired figures are Nov-Mar / Apr-Oct means. These are modelled values over under three years, not a climatology.
