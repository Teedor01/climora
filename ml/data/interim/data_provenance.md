# Data source and provenance register

## Existing weather evidence inspected/copied

The 11 JSON responses in `docs/05-quality/evidence/open-meteo/` were inspected and copied byte-for-byte into `ml/data/raw/open-meteo-evidence/`; original evidence was not overwritten. An inventory is in `ml/data/interim/evidence_inventory.csv`.

- Source: Open-Meteo Forecast API (per verification document dated 27 Dec 2026)
- Local timezone: Africa/Lagos, UTC+01:00
- Location coverage: Abuja; Akaka-Remo, Ogun; Awomukwu, Abia; Baizare, Kaduna; Lagos; Mkpanak/Ibeno, Akwa Ibom; Okopedi/Okobo, Akwa Ibom; Port Harcourt; Sokoto; Ugwuoba, Enugu; Uyo, Akwa Ibom.
- Period in these responses: hourly forecast stamps 2026-12-27 00:00 through 2026-12-28 23:00 local, 48 timestamps per location.
- Data kind: modelled forecast, not station observations.
- Variables in `current`: temperature_2m (°C), relative_humidity_2m (%), apparent_temperature (°C), precipitation (mm), wind_speed_10m (km/h), weather_code; plus time and interval.
- Variables in `hourly`: temperature_2m (°C), precipitation_probability (%), and time.
- Not present in these files: UV index, hourly precipitation amounts, wind gusts. Daily minima/maxima/aggregates cannot be calculated for the complete approved feature set.
- Forecast issue timestamp and lead times: not explicitly preserved in these response payloads; do not infer or represent them as known.
- Retrieval timestamp: not present in the evidence JSON itself; source verification document gives test date only.
- Source/model approval: pending per supplied ML README/config status. Open-Meteo terms identify CC BY 4.0 and free-tier non-commercial use; intended commercial deployment requires review of plan/license.
- Location coordinate concern: verification documentation says returned grid coordinates may differ from supplied coordinates and specifically flags Baizare for validation.

No historical weather or historical forecast endpoint was called. No new data was collected. Inventory rows retain missing provenance fields as explicit text, not fabricated timestamps.


## Historical source investigation and pilot extraction (2026-12-28)

### Open-Meteo Historical Forecast API

- Endpoint recorded in the preserved request metadata: `https://historical-forecast-api.open-meteo.com/v1/forecast`.
- Saved requests use `start_date`, `end_date`, `hourly`, and `timezone=Africa/Lagos`.
- The complete feature request includes `temperature_2m`, `apparent_temperature`, `relative_humidity_2m`, `uv_index`, `is_day`, `precipitation`, `precipitation_probability`, `wind_speed_10m`, and `wind_gusts_10m`.
- The six included locations have successful saved 2025 and 2026 responses with all nine requested hourly variables and no null hourly values for the selected days.
- The Historical Forecast API is a stitched time series of archived forecast-model outputs. It is not station observation data and does not preserve per-row model-run issue timestamps or lead times in the saved response.
- The source API documentation describes forecast archive coverage from around 2022, while the saved probe includes earlier-period requests; the pilot uses only 2025–2026 where the full variable set, including precipitation probability, was present.
- The default model parameter was not explicitly sent in these requests. The dataset uses `best_match_default` to make that limitation visible; it does not claim an explicitly selected model.

### Historical Weather API and matched forecasts

The Open-Meteo Historical Weather API documentation describes ERA5/ERA5-Land and ECMWF IFS analysis/reanalysis products. Those are modelled/reanalysis products, not direct station observations. Its documented variable list includes temperature, apparent temperature, relative humidity, precipitation, wind speed and gusts, but not hourly precipitation probability or UV index in the same way required by the pilot. No successful live Historical Weather API response is included in this archive; the execution environment could not resolve the external API host during this run.

The Previous Runs API documentation describes fixed forecast lead offsets (`previous_day1` through `previous_day7`), which are useful for lead-time skill analysis. The saved probe reports no UV index or precipitation probability for the tested previous-run variables. Therefore a full nine-variable matched forecast vector could not be constructed from that probe. The Historical Forecast stitched series itself does not provide issue times/lead times. The Single Runs API is the documented route for individual archived model runs and their run initialization, but no successful Single Runs API request was available in the saved evidence.

### Raw evidence and extraction

All historical-forecast source body/metadata pairs from the prior probe archive are preserved under `data/raw/historical_forecast-evidence/`. No existing Open-Meteo forecast evidence was overwritten. Per-row source URL, request coordinates, returned grid coordinates, retrieval timestamp, HTTP status, response SHA-256 and raw file path are recorded in `row_provenance.csv`. `forecast_issue_time` and `forecast_lead_time` remain blank rather than being inferred.


## Preserved Previous Runs evidence

The previous-run probe's 298 successful response sidecars and their JSON bodies were copied byte-for-byte from `data/probe/raw/previous_runs/` into `data/raw/previous-runs-evidence/`. Existing files were not overwritten. Sidecars retain the exact URL, retrieval timestamp, HTTP status, response hash and response filename. The probe found fixed-lead weather series for some required features, but no UV index or precipitation probability in the tested previous-run variables. This means the archive is useful evidence for forecast lead-time exploration but does not provide a complete matched feature vector for all nine required weather variables.
