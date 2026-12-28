# Historical weather source investigation — 2026-12-28

## Open-Meteo Historical Forecast API

**Endpoint:** `https://historical-forecast-api.open-meteo.com/v1/forecast`

The preserved probe archive contains 42 historical-forecast request/response pairs with HTTP 200 sidecars, covering seven requested locations and six annual date windows (2021–2026). The six-location pilot consumes the 2025 and 2026 response windows only. The requests ask for all nine required hourly variables:

- `temperature_2m` (°C)
- `apparent_temperature` (°C)
- `relative_humidity_2m` (%)
- `uv_index` (index; unitless)
- `is_day` (boolean flag)
- `precipitation` (mm, preceding-hour accumulation)
- `precipitation_probability` (%)
- `wind_speed_10m` (km/h)
- `wind_gusts_10m` (km/h)

The saved 2025 and 2026 payloads for the six included locations contain all nine fields. The selected 100 local days have complete hourly inputs for every required aggregation. This was tested by reading the actual JSON bodies, not inferred from the documentation.

The API's Historical Forecast documentation describes a continuous hourly series made by stitching early forecast hours from successive model runs. It is model output initialized using observations and other inputs, but the stitched response is not a direct station observation and does not preserve individual run issue times or lead times. The API docs describe archive coverage starting around 2022; the saved probe includes earlier requests, but the pilot intentionally uses only 2025–2026. The saved requests do not explicitly set a model parameter, so `best_match_default` records the API default rather than claiming an explicitly selected model.

## Open-Meteo Historical Weather API

**Endpoint:** `https://archive-api.open-meteo.com/v1/archive`

Official documentation describes ERA5 (from 1940), ERA5-Land (from 1950), and ECMWF IFS analysis from 2017. These are reanalysis/analysis products, not direct station observations. The documented feature set includes temperature, apparent temperature, relative humidity, precipitation, wind speed and wind gusts. UV is listed as a daily variable; precipitation probability is not listed as an archive variable. It therefore cannot alone supply the exact hourly UV/daylight and precipitation-probability inputs required by this template.

No successful Historical Weather API response was present in the repository. A live request attempt from this execution environment failed before reaching the provider because DNS resolution was unavailable (`Temporary failure in name resolution`). No API response has been fabricated or written.

## Forecast issue times and matching

- Historical Forecast API: stitched timeseries; per-row issue time and lead time are not available in the returned series.
- Previous Runs API: exposes fixed lead-offset fields such as `previous_day1` (24 hours before valid time) through longer offsets, depending on model horizon. The saved probe found no UV index or precipitation probability in the tested Previous Runs fields, so it cannot form a complete matched nine-variable feature vector.
- Single Runs API: documentation describes retrieving an individual model run with a `run=` initialization timestamp and its forecast horizon. Documentation states ECMWF IFS HRES archive coverage from March 2024 and other models from 2 April 2026. No successful Single Runs request is preserved here, so exact matching coverage remains unverified.

**Conclusion:** the 100-row pilot is historical forecast model output suitable for human annotation after OD-26/OD-27 decisions. It is not yet suitable for forecast-time evaluation because its per-row issue times/leads are absent. A separate matched Single Runs/Previous Runs collection is required for forecast-time testing.

## Licence, attribution and limits

Open-Meteo's data are licensed CC BY 4.0 and require attribution (“Weather data by Open-Meteo.com”) and an indication of modifications. The provider's current terms restrict the free API to non-commercial use and publish limits of fewer than 10,000 calls/day, 5,000/hour and 600/minute. Its pricing page lists Historical Weather, Historical Forecast, Previous Runs and Single Runs among APIs requiring the Professional plan or higher. Treat data licence and API service entitlement as separate: CC BY 4.0 does not itself grant free API access for a commercial product. Confirm the required plan with Open-Meteo before further collection or deployment.

## Network test in this run

- Historical Forecast saved sidecars: 42/42 HTTP 200.
- Previous Runs saved sidecars: 298/298 HTTP 200 (responses preserved; the saved probe reports no UV index or precipitation probability in the tested fixed-lead fields).
- New live Historical Weather archive request: attempted, no HTTP response; local DNS resolution failed before connection.
- No new raw response was created by the failed attempt.
