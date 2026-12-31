# Live API attempt log — 2026-12-28

A direct request to the Open-Meteo Historical Weather API archive endpoint was attempted for Abuja for 2024-01-15 through 2024-01-16 with the hourly temperature, apparent temperature, humidity, UV, precipitation, wind speed and gust variables. The request did not reach the provider: the execution environment returned `Temporary failure in name resolution`. No HTTP status or response body exists for this attempt, and none was saved as a successful API response.

The repository's previously saved Historical Forecast API responses are separate evidence: their sidecar metadata records HTTP 200 and their original bodies have been preserved under `data/raw/historical-forecast-evidence/`.
