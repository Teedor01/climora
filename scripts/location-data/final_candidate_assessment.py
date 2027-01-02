import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
REPORT_DIR = BASE_DIR / "validation-reports-v2"

BOUNDARY_FILE = REPORT_DIR / "boundary_name_verification.csv"
COORDINATE_FILE = REPORT_DIR / "coordinate_verification.csv"
INVESTIGATION_FILE = REPORT_DIR / "outside_coordinate_investigation.csv"

OUTPUT_FILE = REPORT_DIR / "final_candidate_assessment.csv"

# Check required files
for file in [BOUNDARY_FILE, COORDINATE_FILE, INVESTIGATION_FILE]:
    if not file.exists():
        raise FileNotFoundError(f"Required report not found: {file}")

# Load reports
boundary = pd.read_csv(BOUNDARY_FILE, dtype=str).fillna("")
coordinates = pd.read_csv(COORDINATE_FILE, dtype=str).fillna("")
investigation = pd.read_csv(INVESTIGATION_FILE, dtype=str).fillna("")

# Candidate assessments
assessments = [
    (
        "7932087",
        "LIKELY_DUPLICATE_COORDINATE_DISCREPANCY",
        "Alternate coordinate falls inside Isiala Ngwa South.",
    ),
    (
        "7730013",
        "UNRESOLVED_MAJOR_COORDINATE_DISCREPANCY",
        "Alternate coordinate falls inside Shanga.",
    ),
    (
        "7910346",
        "LIKELY_DUPLICATE_CORROBORATED",
        "Both coordinates fall inside Ifako-Ijaye.",
    ),
    (
        "7910352",
        "LIKELY_DUPLICATE_CORROBORATED",
        "Both coordinates fall inside Oshodi-Isolo.",
    ),
    (
        "7730382",
        "LIKELY_DUPLICATE_COORDINATE_DISCREPANCY",
        "Alternate coordinate falls inside Isiala Ngwa North.",
    ),
    (
        "7730136",
        "LIKELY_DUPLICATE_CORROBORATED",
        "Both coordinates fall inside Ogu/Bolo.",
    ),
    (
        "7932059",
        "LIKELY_DUPLICATE_CORROBORATED",
        "Both coordinates fall inside Makurdi.",
    ),
    (
        "9485483",
        "LIKELY_DUPLICATE_CORROBORATED",
        "Bukuru (7729994) and Buruku Local Government Area (9485483) "
        "both fall inside the official Benue Buruku boundary "
        "(NGA.007.004); pending manual identity review.",
    ),
    (
        "7729953",
        "LIKELY_DUPLICATE_CORROBORATED",
        "Both coordinates fall inside Mbaitoli.",
    ),
    (
        "7873915",
        "LIKELY_DUPLICATE_CORROBORATED",
        "Both coordinates fall inside Koko/Besse.",
    ),
    (
        "7730050",
        "LIKELY_DUPLICATE_CORROBORATED",
        "Both coordinates fall inside Bursari.",
    ),
]

assessment_df = pd.DataFrame(
    assessments, columns=["preferred_id", "decision", "reason"]
)

# Rename columns BEFORE selecting them
boundary = boundary.rename(
    columns={
        "preferred_geonames_id": "preferred_id",
        "result": "boundary_result",
    }
)

coordinates = coordinates.rename(
    columns={
        "result": "coordinate_result",
    }
)

investigation = investigation.rename(
    columns={
        "record_id": "alternate_id",
        "status": "investigation_result",
    }
)

# Merge boundary evidence
boundary_columns = [
    "preferred_id",
    "boundary_lga_name",
    "boundary_lga_code",
    "boundary_source_id",
    "boundary_result",
]

boundary_columns = [col for col in boundary_columns if col in boundary.columns]

assessment_df = assessment_df.merge(
    boundary[boundary_columns],
    on="preferred_id",
    how="left",
)

# Merge coordinate evidence
coordinate_columns = [
    "preferred_id",
    "alternate_id",
    "preferred_inside",
    "alternate_inside",
    "both_inside",
    "distance_km",
    "coordinate_result",
]

coordinate_columns = [col for col in coordinate_columns if col in coordinates.columns]

assessment_df = assessment_df.merge(
    coordinates[coordinate_columns],
    on="preferred_id",
    how="left",
)

# Merge investigation evidence
investigation_columns = [
    "alternate_id",
    "actual_lga",
    "actual_state",
    "distance_from_expected_km",
    "investigation_result",
]

investigation_columns = [
    col for col in investigation_columns if col in investigation.columns
]

if "alternate_id" in assessment_df.columns:
    assessment_df = assessment_df.merge(
        investigation[investigation_columns],
        on="alternate_id",
        how="left",
    )
else:
    print("WARNING: Alternate IDs missing; investigation not merged.")

# Supplemental manual evidence for the Benue Buruku candidate
benue_mask = assessment_df["preferred_id"] == "9485483"

assessment_df.loc[benue_mask, "supplemental_alternate_id"] = "7729994"
assessment_df.loc[benue_mask, "supplemental_boundary_state"] = "Benue"
assessment_df.loc[benue_mask, "supplemental_boundary_lga"] = "Buruku"
assessment_df.loc[benue_mask, "supplemental_boundary_code"] = "NGA.007.004"
assessment_df.loc[benue_mask, "supplemental_preferred_inside"] = "YES"
assessment_df.loc[benue_mask, "supplemental_alternate_inside"] = "YES"
assessment_df.loc[benue_mask, "supplemental_evidence_source"] = (
    "Manual point-in-polygon check against official boundary shapefile"
)
assessment_df.loc[benue_mask, "supplemental_review_note"] = (
    "Both records' coordinates fall inside the same Benue Buruku polygon. "
    "Likely duplicate; source identity requires final manual review."
)

# Explicit review controls
assessment_df["review_status"] = "PENDING_FINAL_MANUAL_REVIEW"
assessment_df["canonical_id_confirmed"] = "NO"
assessment_df["raw_records_modified"] = "NO"

# Save report
assessment_df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig",
)

print("\n========== FINAL CANDIDATE ASSESSMENT ==========")
print("Candidates assessed:", len(assessment_df))

print("Corroborated:", assessment_df["decision"].str.contains("CORROBORATED").sum())

print(
    "Coordinate discrepancies:",
    assessment_df["decision"].str.contains("COORDINATE_DISCREPANCY").sum(),
)

print("Unresolved:", assessment_df["decision"].str.contains("UNRESOLVED").sum())

print("\nAssessment:")
print(
    assessment_df[["preferred_id", "decision", "review_status"]].to_string(index=False)
)

print("\nReport saved to:", OUTPUT_FILE)
print("Original GeoNames records were not modified.")
print("Original manual_review.csv was not modified.")
