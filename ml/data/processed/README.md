# Climora pilot dataset — v0.2.0

`dataset.csv` now contains 100 complete Nigerian location-day weather examples copied into the existing schema. The original header/order is preserved. All seven recommendation-label fields, annotator fields and review status remain blank: no labels or annotator identities have been fabricated.

The 100 examples use the six locations with complete saved Historical Forecast API responses: Abuja, Akaka-Remo (Ogun), Awomukwu (Abia), Lagos, Mkpanak (Ibeno, Akwa Ibom), and Okopedi (Okobo, Akwa Ibom). Dates span January 2025 to December 2026 and all 12 calendar months. Baizare is excluded pending coordinate verification; Port Harcourt, Sokoto, Ugwuoba and Uyo lacked complete saved historical responses in the prior probe archive.

**Important status:** weather-feature complete and ready for annotation setup, but formal annotation is gated on OD-27 approval. Climate zones are explicitly `unclassified` pending a sourced geographic classification. These examples are not training-ready. The source is modelled Historical Forecast API output, not station observations. It is a stitched historical forecast series and has no preserved per-row issue time or lead time.

See `dataset_quality_report.md`, `../interim/data_provenance.md`, and `../interim/row_provenance.csv` for evidence and limitations. No model training was performed.


## Template provenance caveat

The uploaded repository snapshot did not contain `ml/data/templates/labelling_sheet_template.csv`, despite references to it in the previous report. The existing `dataset.csv` was header-only and contained the prior pipeline's 29-column schema. The template file has therefore been reconstructed as a header-only copy of that existing header, and the build script now checks both headers. This preserves the available schema exactly but cannot prove byte-for-byte identity with the absent original template.
