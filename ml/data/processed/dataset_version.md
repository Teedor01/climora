# Dataset version

- Dataset version: `0.2.0` (real weather pilot; annotation pending)
- Status: populated; weather-feature complete; not training-ready
- Prepared: 2026-12-28
- Schema: existing dataset CSV header preserved exactly (29 columns)
- Rows: 100
- Locations: 6
- Date coverage: 2025-01-17 to 2026-12-20
- Labels independently reviewed: 0
- Annotators: 0 assigned / none identified
- Agreement: not calculated
- Training performed: no
- Data source: Open-Meteo Historical Forecast API, modelled stitched forecast time series
- Forecast issue time and lead: unavailable in the Historical Forecast API response; not inferred
- Climate zones: `unclassified`, pending sourced verification
- Exclusions: Baizare pending coordinate verification; Port Harcourt, Sokoto, Ugwuoba and Uyo lack complete saved historical source responses in this pilot
- Outstanding approvals: OD-26 (source/model approval) and OD-27 (labels and annotation protocol)

- Template caveat: original template was absent in the supplied archive; header-only schema copy reconstructed from existing `dataset.csv` header
