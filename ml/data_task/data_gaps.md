# Outstanding data gaps

| # | Gap | Effect | Next step |
|---|---|---|---|
| 1 | No saved history for Port Harcourt, Sokoto, Ugwuoba, Uyo | Uyo (the project's home) and the only semi-arid point are unverified | Run `python -m climora_data.probe`, then `collect` |
| 2 | No north-east location; only Sokoto and Abuja represent the centre and north, and Kaduna (in the earlier API evidence) is not in the list | Model unlikely to generalise to the north | Team adds locations |
| 3 | No observed data to validate modelled values | Accuracy unknown | Request a small NiMet sample for 2 or 3 stations |
| 4 | No dust, particulate or visibility features | Harmattan risk invisible | Decide on `dust_precaution`; probe the air-quality API |
| 5 | Rain probability only from April 2024 | Under three years of complete data | Accept, or drop the feature for a longer history |
| 6 | No past forecasts for UV or rain probability | Cannot fully measure training vs live forecast gap | Keep running `save_forecast` daily |
| 7 | No original NiMet documents filed; rain/wind support is weak | Labels rest partly on press reports | Ask NiMet or collect originals |
| 8 | No Nigerian, evidence-based heat cut-offs found in this search | Labels rely on judgement | Seek expert input |
| 9 | No expert or third reviewer named | Labels cannot be validated | Team assigns |
| 10 | No labelled data yet | No model can be trained | Pilot |
| 11 | Weather source not approved (`source_approved_by` is null) | Collection runs with a warning | Treasure decides |
| 12 | Free Open-Meteo tier is non-commercial | A commercial app needs a paid plan | Team confirms intended use |
