import pandas as pd
from pathlib import Path

root = Path("research/location-data")
report_dir = Path("scripts/location-data/validation-reports-v2")

headers = [
    "geonames_id", "name", "ascii_name", "alternate_names",
    "latitude", "longitude", "feature_class", "feature_code",
    "country_code", "cc2", "admin1_code", "admin2_code",
    "admin3_code", "admin4_code", "population", "elevation",
    "dem", "timezone", "modification_date"
]

geo = pd.read_csv(
    root / "NG" / "NG.txt",
    sep="\t",
    header=None,
    names=headers,
    dtype=str
)

places = geo[geo["feature_class"] == "P"].copy()

assignments = pd.read_csv(
    report_dir / "adm1_00_spatial_assignment_review.csv",
    dtype=str
)

boundary_audit = pd.read_csv(
    report_dir / "all_record_boundary_validation.csv",
    dtype=str
)

required = ["name_match_status", "geonames_id"]
missing = [c for c in required if c not in boundary_audit.columns]
if missing:
    raise ValueError(f"Missing boundary report columns: {missing}")

latitude = pd.to_numeric(places["latitude"], errors="coerce")
longitude = pd.to_numeric(places["longitude"], errors="coerce")

missing_coordinates = latitude.isna() | longitude.isna()

invalid_coordinates = (
    latitude.notna() &
    longitude.notna() &
    (
        ~latitude.between(-90, 90) |
        ~longitude.between(-180, 180)
    )
)

missing_adm1 = (
    places["admin1_code"].isna() |
    places["admin1_code"].str.strip().eq("")
)

missing_adm2 = (
    places["admin2_code"].isna() |
    places["admin2_code"].str.strip().eq("")
)

summary = {
    "total_geonames_records": len(geo),
    "total_populated_places": len(places),
    "unique_populated_place_ids": places["geonames_id"].nunique(),
    "populated_place_feature_codes": places["feature_code"].nunique(),
    "missing_coordinates": int(missing_coordinates.sum()),
    "invalid_coordinates": int(invalid_coordinates.sum()),
    "missing_adm1_codes": int(missing_adm1.sum()),
    "adm1_code_00": int((places["admin1_code"] == "00").sum()),
    "missing_adm2_codes": int(missing_adm2.sum()),
    "adm1_00_spatially_contained": int(
        (assignments["spatial_review_status"] == "CONTAINED_IN_BOUNDARY").sum()
    ),
    "adm1_00_without_boundary_match": int(
        (assignments["spatial_review_status"] == "NO_BOUNDARY_MATCH").sum()
    ),
    "adm2_source_records": len(boundary_audit),
    "adm2_exact_name_matches": int(
        (boundary_audit["name_match_status"] == "EXACT_NAME_MATCH").sum()
    ),
    "adm2_unmatched_names": int(
        (boundary_audit["name_match_status"] == "UNMATCHED").sum()
    ),
}

print("\n========== OD-04 POPULATED PLACE INVENTORY ==========")

for key, value in summary.items():
    print(f"{key}: {value}")

output = pd.DataFrame([
    {"metric": key, "value": value}
    for key, value in summary.items()
])

output_file = report_dir / "od04_populated_place_inventory_summary.csv"
output.to_csv(output_file, index=False)

print("\nSummary saved:", output_file)
