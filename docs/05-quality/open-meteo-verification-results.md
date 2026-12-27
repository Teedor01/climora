# Open-Meteo Forecast API Verification Results

**Project:** Climora
**Verification date:** 27 December 2026
**API provider:** Open-Meteo Forecast API
**Verification method:** Direct API requests using PowerShell

## 1. Objective

The purpose of this test was to check whether the Open-Meteo Forecast API could return usable weather forecast data for selected locations in Nigeria.

The tests covered 11 supplied location coordinates, consisting of five major cities and six villages or communities.

The responses were saved as JSON evidence files in:

`docs/05-quality/evidence/open-meteo/`

## 2. Test Method

The API requests were made directly from PowerShell using `Invoke-RestMethod`.

The requests used the following parameters:

- Current weather: temperature, relative humidity, apparent temperature, precipitation, wind speed and weather code.
- Hourly forecast: temperature and precipitation probability.
- Forecast period: two days.
- Timezone: `Africa/Lagos`.

Each request returned a JSON response that could be inspected and saved.

**Important:** These tests were made directly against Open-Meteo. They did not pass through Climora's Laravel backend.

## 3. Test Results Summary

The following results were observed across the 11 requests:

- All 11 requests returned usable JSON responses.
- Each response contained 48 hourly forecast records.
- The requested current weather fields were present.
- The hourly response contained temperature and precipitation probability.
- Metric units were returned for the requested weather measurements.
- All responses used the `Africa/Lagos` timezone with a UTC offset of +3600 seconds.
- The API returned forecast-grid coordinates, which differed slightly from some of the supplied input coordinates.
- Wind gusts, UV index and day/night indicator were not included in the tested responses.

## 4. Location Results

The coordinates below are those returned by the API, not necessarily the exact coordinates supplied in the requests.

| Location                  | Returned latitude | Returned longitude | Temperature (°C) | Humidity (%) | Hourly records |
| ------------------------- | ----------------: | -----------------: | ---------------: | -----------: | -------------: |
| Abuja                     |          9.103691 |          7.4025974 |             34.1 |           21 |             48 |
| Akaka-Remo, Ogun          |          6.924429 |           3.718381 |             31.4 |           61 |             48 |
| Awomukwu, Abia            |          5.377856 |          7.5993376 |             33.0 |           47 |             48 |
| Baizare, Kaduna           |          9.033392 |           6.306228 |             36.3 |           16 |             48 |
| Lagos                     |         6.5026364 |           3.397651 |             29.7 |           76 |             48 |
| Mkpanak, Ibeno, Akwa Ibom |          4.534271 |          7.6721315 |             28.3 |           76 |             48 |
| Okopedi, Okobo, Akwa Ibom |         4.7451673 |            8.20871 |             29.0 |           72 |             48 |
| Port Harcourt             |          4.815466 |            7.03125 |             30.7 |           65 |             48 |
| Sokoto                    |        13.0404215 |          5.2411284 |             29.5 |           15 |             48 |
| Ugwuoba, Enugu            |           6.29174 |           7.154812 |             33.3 |           36 |             48 |
| Uyo, Akwa Ibom            |          5.026362 |           7.938994 |             28.8 |           75 |             48 |

These values demonstrate that the API returned weather data for all supplied coordinate requests. They do not independently establish that every coordinate correctly identifies its named village or community. In particular, the Baizare coordinates should be checked before they are used in the application.

## 5. Response Structure and Units

### 5.1 Current weather fields

The tested responses contained:

- `time`
- `interval`
- `temperature_2m`
- `relative_humidity_2m`
- `apparent_temperature`
- `precipitation`
- `wind_speed_10m`
- `weather_code`

### 5.2 Hourly forecast fields

The tested hourly responses contained:

- `time`
- `temperature_2m`
- `precipitation_probability`

Each location returned 48 hourly records.

### 5.3 Units and timezone

The responses included metric units:

| Measurement               | Unit     |
| ------------------------- | -------- |
| Temperature               | °C       |
| Apparent temperature      | °C       |
| Relative humidity         | %        |
| Precipitation             | mm       |
| Wind speed                | km/h     |
| Precipitation probability | %        |
| Weather code              | WMO code |

The timezone returned was `Africa/Lagos`, with a UTC offset of 3600 seconds.

The test confirmed local-time timestamps in the response. It did not test UTC timestamp handling or conversion within Climora.

## 6. Verification Checklist

| ID    | Verification item                         | Result     | Observation                                                                                                    |
| ----- | ----------------------------------------- | ---------- | -------------------------------------------------------------------------------------------------------------- |
| OM-01 | Open-Meteo API accessibility              | PASS       | All 11 requests returned usable JSON responses.                                                                |
| OM-02 | Coordinate-based forecast requests        | PASS       | The API returned forecast data for all 11 supplied coordinate requests.                                        |
| OM-03 | Required current weather fields           | PARTIAL    | Six requested weather measurements were returned, but gusts, UV index and day/night indicator were not tested. |
| OM-04 | 48-hourly-record availability             | PASS       | Each response contained 48 hourly records.                                                                     |
| OM-05 | Metric units and UTC timestamps           | PARTIAL    | Metric units and Africa/Lagos local timestamps were returned. UTC handling was not tested.                     |
| OM-06 | Response validation                       | NOT TESTED | Laravel-side or application-level response validation was not tested.                                          |
| OM-07 | Handling incomplete provider responses    | NOT TESTED | Application behaviour when expected fields are missing was not tested.                                         |
| OM-08 | Timeout and network failure handling      | NOT TESTED | No timeout or network failure scenarios were tested.                                                           |
| OM-09 | HTTP rate-limit and server-error handling | NOT TESTED | HTTP 429 and server-error scenarios were not tested.                                                           |
| OM-10 | Weather data storage                      | NOT TESTED | Database storage through the Climora backend was not tested.                                                   |

## 7. Limitations

The verification was limited to direct requests to the Open-Meteo Forecast API.

The following areas remain outside the scope of the completed tests:

1. Integration of Open-Meteo with the Laravel backend.
2. Backend response validation and data transformation.
3. Saving weather information to the Climora database.
4. Handling provider timeouts, network failures and rate limits.
5. Verification of UTC timestamp conversion.
6. Testing all required current and hourly weather fields.
7. Confirming the accuracy of village and community coordinates.
8. Testing the Open-Meteo Air Quality API.

The results should therefore be treated as provider-level API verification, not proof of complete application integration or forecast accuracy.

## 8. Evidence Register

The following raw JSON files were saved as evidence:

1. `evidence/open-meteo/abuja.json`
2. `evidence/open-meteo/akaka-remo-ogun.json`
3. `evidence/open-meteo/awomukwu-abia.json`
4. `evidence/open-meteo/baizare-kaduna.json`
5. `evidence/open-meteo/lagos.json`
6. `evidence/open-meteo/mkpanak-ibeno-akwa-ibom.json`
7. `evidence/open-meteo/okopedi-okobo-akwa-ibom.json`
8. `evidence/open-meteo/port-harcourt.json`
9. `evidence/open-meteo/sokoto.json`
10. `evidence/open-meteo/ugwuoba-enugu.json`
11. `evidence/open-meteo/uyo-akwa-ibom.json`

All files are stored under:

`docs/05-quality/evidence/open-meteo/`

## 9. Conclusion

The direct API tests confirmed that Open-Meteo returned usable forecast JSON responses for all 11 supplied Nigerian coordinate requests. Each response contained 48 hourly forecast records, the requested current weather measurements and metric units.

However, the tests did not cover all weather fields required by the application, nor did they verify the Laravel integration, response validation, database storage or error handling.

The Open-Meteo provider-level accessibility check can be considered successful, but full backend integration verification remains outstanding.

## 10. Recommended Next Steps

1. Compare the requested weather fields with Climora's approved technical requirements.
2. Extend the API request to include any missing required current and hourly measurements.
3. Verify the supplied village and community coordinates, especially Baizare.
4. Test the weather API through the Laravel backend once the integration is available.
5. Verify response validation, data storage and error handling.
6. Test UTC timestamp handling and confirm the expected timezone strategy.
7. Update the main external API verification report after the remaining checks are completed.

---

**Prepared as evidence for Climora Issue #4 – Verify External API Integrations.**
