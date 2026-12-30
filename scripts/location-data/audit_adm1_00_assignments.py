import pandas as pd
from pathlib import Path

report_dir = Path("scripts/location-data/validation-reports-v2")

assignment_file = report_dir / "adm1_00_spatial_assignment_review.csv"

assignments = pd.read_csv(
    assignment_file,
    dtype=str
)

required = [
    "geonames_id",
    "name",
    "admin1_code",
    "admin2_code",
    "adm1_name",
    "adm1_pcode",
    "adm2_name",
    "adm2_pcode",
    "spatial_review_status"
]

missing = [c for c in required if c not in assignments.columns]
if missing:
    raise ValueError(f"Missing required columns: {missing}")

audit = assignments.copy()

audit["boundary_state_association_valid"] = (
    audit["adm1_name"].notna() &
    audit["adm1_pcode"].notna() &
    audit["adm2_name"].notna() &
    audit["adm2_pcode"].notna()
)

audit["assignment_review_status"] = audit.apply(
    lambda row: (
        "PROVISIONAL_SPATIAL_ASSIGNMENT_VALID_BOUNDARY_METADATA"
        if row["boundary_state_association_valid"]
        else "PENDING_MANUAL_ADMIN_REVIEW"
    ),
    axis=1
)

audit["administrative_truth_confirmed"] = "NO"

output_columns = [
    "geonames_id",
    "name",
    "adm2_name",
    "adm2_pcode",
    "adm1_name",
    "adm1_pcode",
    "admin1_code",
    "admin2_code",
    "spatial_review_status",
    "boundary_state_association_valid",
    "assignment_review_status",
    "administrative_truth_confirmed"
]

audit = audit[output_columns]

output_file = report_dir / "adm1_00_assignment_state_audit.csv"
audit.to_csv(output_file, index=False)

print("\n========== ADM1=00 ASSIGNMENT STATE AUDIT ==========")
print("Input rows:", len(assignments))
print("Unique GeoNames IDs:", assignments["geonames_id"].nunique())

print(
    "Valid boundary state associations:",
    int(audit["boundary_state_association_valid"].sum())
)

print(
    "Missing boundary state associations:",
    int((~audit["boundary_state_association_valid"]).sum())
)

print("\nAssigned state distribution:")
print(audit["adm1_name"].value_counts(dropna=False).to_string())

print("\nAssignment review status:")
print(audit["assignment_review_status"].value_counts().to_string())

print("\nReport saved:", output_file)
print("Source administrative codes remain unchanged.")
print("Spatial assignments remain provisional.")
