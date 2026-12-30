import csv
import re
import unicodedata
from pathlib import Path

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
from shapely.ops import nearest_points
from pyproj import Geod

# --------------------------------------------------
# 1. PATHS AND CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[1]
DATA_DIR = PROJECT_ROOT / "research" / "location-data"

SOURCE_FILE = DATA_DIR / "NG" / "NG.txt"
BOUNDARY_FILE = DATA_DIR / "official-boundaries" / "nga_admin2.shp"

OUTPUT_DIR = BASE_DIR / "validation-reports-v2"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "all_record_boundary_validation.csv"
SUMMARY_FILE = OUTPUT_DIR / "all_record_boundary_summary.csv"

# WGS84 ellipsoid for nationwide geodesic distance calculations.
GEOD = Geod(ellps="WGS84")

FIELDS = [
    "geonameid",
    "name",
    "asciiname",
    "alternatenames",
    "latitude",
    "longitude",
    "feature_class",
    "feature_code",
    "country_code",
    "cc2",
    "admin1_code",
    "admin2_code",
    "admin3_code",
    "admin4_code",
    "population",
    "elevation",
    "dem",
    "timezone",
    "modification_date",
]


# --------------------------------------------------
# 2. NORMALIZATION
# --------------------------------------------------


def normalize(value):
    if pd.isna(value):
        return ""

    value = unicodedata.normalize("NFKD", str(value))
    value = "".join(
        character for character in value if not unicodedata.combining(character)
    )

    value = value.lower().replace("&", " and ")
    value = re.sub(
        r"\b(local government area|lga|state)\b",
        " ",
        value,
    )
    value = re.sub(r"[^a-z0-9]+", "", value)

    return value


# --------------------------------------------------
# 3. LOAD ALL NIGERIAN ADM2 RECORDS
# --------------------------------------------------


def load_adm2_records():
    if not SOURCE_FILE.exists():
        raise FileNotFoundError(SOURCE_FILE)

    records = []
    malformed_adm2_rows = []

    with SOURCE_FILE.open(
        "r",
        encoding="utf-8",
        newline="",
    ) as source:
        reader = csv.reader(source, delimiter="\t")

        for line_number, row in enumerate(reader, start=1):

            # Identify malformed Nigerian ADM2 rows rather
            # than silently dropping them.
            if len(row) != len(FIELDS):

                if (
                    len(row) > 8
                    and row[6] == "A"
                    and row[7] == "ADM2"
                    and row[8] == "NG"
                ):
                    malformed_adm2_rows.append(line_number)

                continue

            record = dict(zip(FIELDS, row))

            if (
                record["country_code"] == "NG"
                and record["feature_class"] == "A"
                and record["feature_code"] == "ADM1"
            ):
                records.append(record)

            elif (
                record["country_code"] == "NG"
                and record["feature_class"] == "A"
                and record["feature_code"] == "ADM2"
            ):
                records.append(record)

    if malformed_adm2_rows:
        raise ValueError(
            "Malformed Nigerian ADM2 source rows found at lines: "
            + ", ".join(map(str, malformed_adm2_rows))
        )

    adm1_records = {
        record["admin1_code"]: record["name"]
        for record in records
        if record["feature_code"] == "ADM1"
    }

    adm2_records = [record for record in records if record["feature_code"] == "ADM2"]

    if not adm2_records:
        raise ValueError("No Nigerian ADM2 records were loaded.")

    return adm1_records, adm2_records


# --------------------------------------------------
# 4. LOAD OFFICIAL BOUNDARIES
# --------------------------------------------------


def load_boundaries():
    if not BOUNDARY_FILE.exists():
        raise FileNotFoundError(BOUNDARY_FILE)

    boundaries = gpd.read_file(BOUNDARY_FILE)

    required_columns = [
        "adm1_name",
        "adm2_name",
        "adm2_pcode",
        "adm2_srcid",
        "area_sqkm",
        "geometry",
    ]

    missing_columns = [
        column for column in required_columns if column not in boundaries.columns
    ]

    if missing_columns:
        raise ValueError(f"Boundary file is missing columns: {missing_columns}")

    if boundaries.crs is None:
        raise ValueError(
            "Boundary CRS is missing. Cannot safely perform " "point-in-polygon checks."
        )

    if boundaries.crs.to_epsg() != 4326:
        boundaries = boundaries.to_crs(epsg=4326)

    if boundaries.geometry.isna().any():
        raise ValueError("Boundary file contains missing geometries.")

    if boundaries.geometry.is_empty.any():
        raise ValueError("Boundary file contains empty geometries.")

    if not boundaries.geometry.is_valid.all():
        raise ValueError("Boundary file contains invalid geometries.")

    boundaries = boundaries.copy()

    boundaries["_normalized_state"] = boundaries["adm1_name"].apply(normalize)

    boundaries["_normalized_lga"] = boundaries["adm2_name"].apply(normalize)

    return boundaries


# --------------------------------------------------
# 5. VALIDATE EVERY ADM2 RECORD
# --------------------------------------------------


def validate_records(adm1_records, adm2_records, boundaries):

    results = []

    for record in adm2_records:

        geoname_id = record["geonameid"]
        source_name = record["name"]

        state_code = record["admin1_code"]
        source_state = adm1_records.get(
            state_code,
            "UNKNOWN STATE",
        )

        normalized_state = normalize(source_state)
        normalized_name = normalize(source_name)

        try:
            latitude = float(record["latitude"])
            longitude = float(record["longitude"])

            coordinates_valid = -90 <= latitude <= 90 and -180 <= longitude <= 180

        except (ValueError, TypeError):
            latitude = None
            longitude = None
            coordinates_valid = False

        # Match only within the corresponding state.
        state_boundaries = boundaries[
            boundaries["_normalized_state"] == normalized_state
        ]

        name_matches = state_boundaries[
            state_boundaries["_normalized_lga"] == normalized_name
        ]

        match_count = len(name_matches)

        if match_count == 0:
            name_match_status = "UNMATCHED"

        elif match_count == 1:
            name_match_status = "EXACT_NAME_MATCH"

        else:
            name_match_status = "AMBIGUOUS"

        point = None

        if coordinates_valid:
            point = Point(longitude, latitude)

        # Independently identify every boundary containing
        # the source coordinate within the same state.
        containing_boundaries = []

        if point is not None:

            for _, boundary in state_boundaries.iterrows():

                if boundary.geometry.covers(point):
                    containing_boundaries.append(boundary)

        # Determine whether the coordinate falls inside
        # the polygon(s) matching the source name.
        point_in_named_boundary = "NOT_CHECKED"

        if point is not None and match_count > 0:

            inside_named = any(
                boundary.geometry.covers(point)
                for _, boundary in name_matches.iterrows()
            )

            point_in_named_boundary = "YES" if inside_named else "NO"

        # Keep name matching and spatial evidence separate.
        if not coordinates_valid:
            spatial_status = "INVALID_COORDINATES"

        elif len(containing_boundaries) == 0:
            spatial_status = "NO_CONTAINING_STATE_BOUNDARY"

        elif len(containing_boundaries) > 1:
            spatial_status = "MULTIPLE_CONTAINING_BOUNDARIES"

        elif match_count == 0:
            spatial_status = "NAME_UNMATCHED_SPATIAL_CANDIDATE"

        elif point_in_named_boundary == "YES":
            spatial_status = "INSIDE_NAMED_BOUNDARY"

        else:
            spatial_status = "OUTSIDE_NAMED_BOUNDARY"

        # Overall assessment does not automatically approve
        # an unmatched record based on spatial containment.
        if not coordinates_valid:
            assessment_status = "INVALID_COORDINATES"

        elif name_match_status == "AMBIGUOUS":
            assessment_status = "AMBIGUOUS_NAME_MATCH"

        elif name_match_status == "UNMATCHED":
            if containing_boundaries:
                assessment_status = "UNMATCHED_NAME_REQUIRES_REVIEW"
            else:
                assessment_status = "UNMATCHED_NAME_AND_SPATIAL_REVIEW"

        elif spatial_status == "INSIDE_NAMED_BOUNDARY":
            assessment_status = "NAME_AND_SPATIAL_MATCH"

        else:
            assessment_status = "NAME_COORDINATE_DISCREPANCY"

        matched_names = "; ".join(
            str(boundary["adm2_name"]) for _, boundary in name_matches.iterrows()
        )

        matched_codes = "; ".join(
            str(boundary["adm2_pcode"]) for _, boundary in name_matches.iterrows()
        )

        matched_source_ids = "; ".join(
            str(boundary["adm2_srcid"]) for _, boundary in name_matches.iterrows()
        )

        containing_names = "; ".join(
            str(boundary["adm2_name"]) for boundary in containing_boundaries
        )

        containing_codes = "; ".join(
            str(boundary["adm2_pcode"]) for boundary in containing_boundaries
        )

        # --------------------------------------------------
        # Geodesic distance diagnostics (WGS84)
        # --------------------------------------------------

        distance_to_named_boundary_km = ""

        nearest_alternative_lga = ""
        nearest_alternative_lga_code = ""
        distance_to_nearest_alternative_km = ""

        if point is not None:

            # Distance from the source coordinate to the
            # boundary polygon(s) matching its source name.
            if match_count > 0:

                named_distances = []

                for _, boundary in name_matches.iterrows():

                    nearest_on_boundary = nearest_points(
                        point,
                        boundary.geometry.boundary,
                    )[1]

                    _, _, distance_m = GEOD.inv(
                        longitude,
                        latitude,
                        nearest_on_boundary.x,
                        nearest_on_boundary.y,
                    )

                    named_distances.append(distance_m / 1000)

                distance_to_named_boundary_km = round(min(named_distances), 3)

            # Find the nearest alternative LGA in the same state.
            alternative_boundaries = state_boundaries[
                ~state_boundaries.index.isin(name_matches.index)
            ]

            alternative_distances = []

            for _, boundary in alternative_boundaries.iterrows():

                if boundary.geometry.covers(point):
                    distance_km = 0.0

                else:
                    nearest_on_boundary = nearest_points(
                        point,
                        boundary.geometry.boundary,
                    )[1]

                    _, _, distance_m = GEOD.inv(
                        longitude,
                        latitude,
                        nearest_on_boundary.x,
                        nearest_on_boundary.y,
                    )

                    distance_km = distance_m / 1000

                alternative_distances.append(
                    (
                        distance_km,
                        str(boundary["adm2_name"]),
                        str(boundary["adm2_pcode"]),
                    )
                )

            if alternative_distances:

                nearest = min(
                    alternative_distances,
                    key=lambda item: item[0],
                )

                distance_to_nearest_alternative_km = round(nearest[0], 3)
                nearest_alternative_lga = nearest[1]
                nearest_alternative_lga_code = nearest[2]

        notes = []

        if source_state == "UNKNOWN STATE":
            notes.append("GeoNames ADM1 code has no matching state name.")

        if not coordinates_valid:
            notes.append("Source coordinates are missing or invalid.")

        if match_count == 0:
            notes.append("No normalized LGA name match in the source state.")

        elif match_count > 1:
            notes.append("Multiple official polygons match the normalized name.")

        if coordinates_valid and match_count > 0 and point_in_named_boundary == "NO":
            notes.append(
                "Source coordinate is outside the polygon matching "
                "the source LGA name."
            )

        if coordinates_valid and match_count == 0 and containing_boundaries:
            notes.append(
                "Containing polygon is spatial evidence only; "
                "it is not an automatic canonical assignment."
            )

        if len(containing_boundaries) > 1:
            notes.append(
                "Coordinate is covered by multiple state polygons; "
                "requires geometry review."
            )

        if coordinates_valid and not containing_boundaries:
            notes.append(
                "Coordinate is not covered by an official polygon "
                "in the matched state."
            )

        results.append(
            {
                "geonames_id": geoname_id,
                "source_name": source_name,
                "ascii_name": record["asciiname"],
                "alternate_names": record["alternatenames"],
                "state_code": state_code,
                "source_state": source_state,
                "admin2_code": record["admin2_code"],
                "latitude": record["latitude"],
                "longitude": record["longitude"],
                "boundary_name_match_count": match_count,
                "matched_boundary_lga": matched_names,
                "matched_boundary_code": matched_codes,
                "matched_boundary_source_id": matched_source_ids,
                "name_match_status": name_match_status,
                "point_in_named_boundary": point_in_named_boundary,
                "containing_boundary_count": len(containing_boundaries),
                "containing_boundary_lga": containing_names,
                "containing_boundary_code": containing_codes,
                "distance_to_named_boundary_km": distance_to_named_boundary_km,
                "nearest_alternative_lga": nearest_alternative_lga,
                "nearest_alternative_lga_code": nearest_alternative_lga_code,
                "distance_to_nearest_alternative_km": distance_to_nearest_alternative_km,
                "spatial_status": spatial_status,
                "assessment_status": assessment_status,
                "notes": " ".join(notes),
                "canonical_name_approved": "NO",
                "raw_source_modified": "NO",
            }
        )

    return pd.DataFrame(results)


# --------------------------------------------------
# 6. BUILD STATE SUMMARY
# --------------------------------------------------


def build_summary(report, boundaries):

    summary_rows = []

    all_states = sorted(
        set(report["source_state"].unique()) | set(boundaries["adm1_name"].unique())
    )

    for state in all_states:

        source_group = report[report["source_state"] == state]

        boundary_group = boundaries[boundaries["adm1_name"] == state]

        summary_rows.append(
            {
                "state": state,
                "source_adm2_records": len(source_group),
                "official_boundary_polygons": len(boundary_group),
                "exact_name_matches": (
                    source_group["name_match_status"] == "EXACT_NAME_MATCH"
                ).sum(),
                "unmatched_names": (
                    source_group["name_match_status"] == "UNMATCHED"
                ).sum(),
                "ambiguous_names": (
                    source_group["name_match_status"] == "AMBIGUOUS"
                ).sum(),
                "inside_named_boundary": (
                    source_group["spatial_status"] == "INSIDE_NAMED_BOUNDARY"
                ).sum(),
                "outside_named_boundary": (
                    source_group["spatial_status"] == "OUTSIDE_NAMED_BOUNDARY"
                ).sum(),
                "unmatched_with_spatial_candidate": (
                    source_group["spatial_status"] == "NAME_UNMATCHED_SPATIAL_CANDIDATE"
                ).sum(),
                "without_containing_boundary": (
                    source_group["spatial_status"] == "NO_CONTAINING_STATE_BOUNDARY"
                ).sum(),
                "invalid_coordinates": (
                    source_group["spatial_status"] == "INVALID_COORDINATES"
                ).sum(),
            }
        )

    return pd.DataFrame(summary_rows)


# --------------------------------------------------
# 7. MAIN
# --------------------------------------------------


def main():

    print("Loading GeoNames ADM1 and ADM2 records...")

    adm1_records, adm2_records = load_adm2_records()

    print("GeoNames ADM1 areas:", len(adm1_records))
    print("GeoNames ADM2 records:", len(adm2_records))

    print("\nLoading official boundary polygons...")

    boundaries = load_boundaries()

    print("Official boundary polygons:", len(boundaries))
    print("Boundary CRS:", boundaries.crs)

    print("\nValidating all ADM2 records...")

    report = validate_records(
        adm1_records,
        adm2_records,
        boundaries,
    )

    # Enforce one output row per source ADM2 record.
    if len(report) != len(adm2_records):
        raise ValueError("Output row count does not equal source ADM2 count.")

    if report["geonames_id"].duplicated().any():
        duplicates = report.loc[
            report["geonames_id"].duplicated(keep=False),
            "geonames_id",
        ].tolist()

        raise ValueError(f"Duplicate GeoNames IDs in output: {duplicates}")

    summary = build_summary(report, boundaries)

    report.to_csv(
        OUTPUT_FILE,
        index=False,
        encoding="utf-8-sig",
    )

    summary.to_csv(
        SUMMARY_FILE,
        index=False,
        encoding="utf-8-sig",
    )

    print("\n========== FULL BOUNDARY VALIDATION ==========")

    print("Source ADM2 records:", len(adm2_records))
    print("Output rows:", len(report))
    print("Unique GeoNames IDs:", report["geonames_id"].nunique())

    print(
        "Exact name matches:",
        (report["name_match_status"] == "EXACT_NAME_MATCH").sum(),
    )

    print(
        "Unmatched names:",
        (report["name_match_status"] == "UNMATCHED").sum(),
    )

    print(
        "Ambiguous names:",
        (report["name_match_status"] == "AMBIGUOUS").sum(),
    )

    print(
        "Inside named boundary:",
        (report["spatial_status"] == "INSIDE_NAMED_BOUNDARY").sum(),
    )

    print(
        "Outside named boundary:",
        (report["spatial_status"] == "OUTSIDE_NAMED_BOUNDARY").sum(),
    )

    print(
        "Unmatched names with spatial candidates:",
        (report["spatial_status"] == "NAME_UNMATCHED_SPATIAL_CANDIDATE").sum(),
    )

    print(
        "Without containing state boundary:",
        (report["spatial_status"] == "NO_CONTAINING_STATE_BOUNDARY").sum(),
    )

    print(
        "Invalid coordinates:",
        (report["spatial_status"] == "INVALID_COORDINATES").sum(),
    )

    print("\nReports saved:")
    print(OUTPUT_FILE)
    print(SUMMARY_FILE)

    print("\nAll source ADM2 records retained.")
    print("No canonical names automatically approved.")
    print("No raw source records modified.")


if __name__ == "__main__":
    main()
