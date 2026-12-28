
import csv
import math
import re
import unicodedata
from collections import defaultdict
from difflib import SequenceMatcher
from itertools import combinations
from pathlib import Path

SOURCE = Path("NG/NG.txt")
OUTPUT = Path("validation-reports-v2")
OUTPUT.mkdir(exist_ok=True)

FIELDS = [
    "geonameid", "name", "asciiname", "alternatenames",
    "latitude", "longitude", "feature_class", "feature_code",
    "country_code", "cc2", "admin1_code", "admin2_code",
    "admin3_code", "admin4_code", "population", "elevation",
    "dem", "timezone", "modification_date"
]

SIMILARITY_THRESHOLD = 0.82
NEARBY_DISTANCE_KM = 5

DIRECTION_WORDS = {"north", "south", "east", "west"}


def normalize(value):
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(
        c for c in value if not unicodedata.combining(c)
    )
    value = value.lower().replace("&", " and ")
    value = re.sub(
        r"\b(local government area|lga)\b", " ", value
    )
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


def direction_conflict(name_a, name_b):
    """
    Detect opposing directional subdivisions sharing a base name.
    Examples: Ibadan North East vs Ibadan South East.
    """

    tokens_a = set(name_a.split())
    tokens_b = set(name_b.split())

    opposite_pairs = [
        ("north", "south"),
        ("east", "west"),
    ]

    for first, second in opposite_pairs:
        if (
            first in tokens_a
            and second in tokens_b
        ) or (
            second in tokens_a
            and first in tokens_b
        ):
            return True

    return False


def distance_km(a, b):
    lat1 = math.radians(a["lat"])
    lon1 = math.radians(a["lon"])
    lat2 = math.radians(b["lat"])
    lon2 = math.radians(b["lon"])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    x = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return 6371 * 2 * math.asin(math.sqrt(x))


def write_csv(filename, rows):
    if not rows:
        print(f"{filename}: no records")
        return

    with (OUTPUT / filename).open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(
            file, fieldnames=list(rows[0].keys())
        )
        writer.writeheader()
        writer.writerows(rows)


if not SOURCE.exists():
    raise SystemExit(
        f"Source file not found: {SOURCE.resolve()}\n"
        "Run this script from the location-data directory."
    )


# --------------------------------------------------
# 1. LOAD NIGERIAN ADMINISTRATIVE RECORDS
# --------------------------------------------------

records = []

with SOURCE.open(encoding="utf-8") as file:
    reader = csv.reader(file, delimiter="\t")

    for row in reader:
        if len(row) != len(FIELDS):
            continue

        record = dict(zip(FIELDS, row))

        if (
            record["country_code"] == "NG"
            and record["feature_class"] == "A"
        ):
            records.append(record)


adm1 = {
    r["admin1_code"]: r["name"]
    for r in records
    if r["feature_code"] == "ADM1"
}

adm2 = [
    r for r in records
    if r["feature_code"] == "ADM2"
]


# --------------------------------------------------
# 2. NORMALIZE NAMES AND VALIDATE COORDINATES
# --------------------------------------------------

for r in adm2:
    r["state"] = adm1.get(
        r["admin1_code"], "UNKNOWN STATE"
    )

    r["normalized_name"] = normalize(r["name"])

    try:
        r["lat"] = float(r["latitude"])
        r["lon"] = float(r["longitude"])

        r["coordinates_valid"] = (
            -90 <= r["lat"] <= 90
            and -180 <= r["lon"] <= 180
        )

    except (ValueError, TypeError):
        r["lat"] = None
        r["lon"] = None
        r["coordinates_valid"] = False


# --------------------------------------------------
# 3. STRUCTURAL VALIDATION
# --------------------------------------------------

structural_issues = []
seen_codes = defaultdict(list)
seen_names = defaultdict(list)
by_state = defaultdict(list)

for r in adm2:
    by_state[r["admin1_code"]].append(r)

    if not r["admin1_code"] or not r["admin2_code"]:
        structural_issues.append({
            "geonameid": r["geonameid"],
            "name": r["name"],
            "state": r["state"],
            "issue": "MISSING_ADMIN_CODE",
            "details": "ADM1 or ADM2 code is missing"
        })

    if not r["name"].strip():
        structural_issues.append({
            "geonameid": r["geonameid"],
            "name": r["name"],
            "state": r["state"],
            "issue": "MISSING_NAME",
            "details": "ADM2 name is empty"
        })

    if not r["coordinates_valid"]:
        structural_issues.append({
            "geonameid": r["geonameid"],
            "name": r["name"],
            "state": r["state"],
            "issue": "INVALID_COORDINATES",
            "details": "Coordinates are missing or outside valid ranges"
        })

    seen_codes[r["admin2_code"]].append(r)

    seen_names[
        (r["admin1_code"], r["normalized_name"])
    ].append(r)


# Duplicate administrative codes
for code, group in seen_codes.items():
    if code and len(group) > 1:
        structural_issues.append({
            "geonameid": ";".join(
                x["geonameid"] for x in group
            ),
            "name": "; ".join(
                x["name"] for x in group
            ),
            "state": group[0]["state"],
            "issue": "DUPLICATE_ADMIN2_CODE",
            "details": (
                f"Admin2 code {code} is shared by multiple records"
            )
        })


# Duplicate normalized names
for key, group in seen_names.items():
    if key[1] and len(group) > 1:
        structural_issues.append({
            "geonameid": ";".join(
                x["geonameid"] for x in group
            ),
            "name": "; ".join(
                x["name"] for x in group
            ),
            "state": group[0]["state"],
            "issue": "DUPLICATE_NORMALIZED_NAME",
            "details": "Names normalize to the same value"
        })


# --------------------------------------------------
# 4. PAIR-BASED NAME AND DISTANCE REVIEW
# --------------------------------------------------

pair_reviews = []
nearby_pairs = []

for state_code, group in by_state.items():

    for a, b in combinations(group, 2):

        similarity = SequenceMatcher(
            None,
            a["normalized_name"],
            b["normalized_name"]
        ).ratio()

        if (
            a["coordinates_valid"]
            and b["coordinates_valid"]
        ):
            distance = distance_km(a, b)
        else:
            distance = None

        conflict = direction_conflict(
            a["normalized_name"],
            b["normalized_name"]
        )

        # Record nearby pairs once.
        if (
            distance is not None
            and distance <= NEARBY_DISTANCE_KM
        ):
            nearby_pairs.append({
                "state": a["state"],
                "name_1": a["name"],
                "id_1": a["geonameid"],
                "name_2": b["name"],
                "id_2": b["geonameid"],
                "distance_km": round(distance, 2),
                "name_similarity": round(similarity, 2)
            })

        # Classify similar names.
        if conflict:
            category = "SIMILAR_BUT_DIRECTIONAL"

        elif (
            similarity >= SIMILARITY_THRESHOLD
            and distance is not None
            and distance <= NEARBY_DISTANCE_KM
        ):
            category = "POSSIBLE_DUPLICATE_CANDIDATE"

        elif similarity >= SIMILARITY_THRESHOLD:
            category = "SIMILAR_NAME_REVIEW"

        else:
            category = None

        if category:
            pair_reviews.append({
                "state": a["state"],
                "category": category,
                "name_1": a["name"],
                "id_1": a["geonameid"],
                "admin2_code_1": a["admin2_code"],
                "name_2": b["name"],
                "id_2": b["geonameid"],
                "admin2_code_2": b["admin2_code"],
                "name_similarity": round(similarity, 2),
                "distance_km": (
                    round(distance, 2)
                    if distance is not None
                    else ""
                ),
                "note": (
                    "Requires review; not confirmed as duplicate"
                )
            })


# --------------------------------------------------
# 5. CROSS-STATE NAME MATCHES
# --------------------------------------------------

cross_state = []

for a, b in combinations(adm2, 2):

    if a["admin1_code"] == b["admin1_code"]:
        continue

    similarity = SequenceMatcher(
        None,
        a["normalized_name"],
        b["normalized_name"]
    ).ratio()

    if similarity >= 0.90:
        cross_state.append({
            "name_1": a["name"],
            "state_1": a["state"],
            "id_1": a["geonameid"],
            "name_2": b["name"],
            "state_2": b["state"],
            "id_2": b["geonameid"],
            "similarity": round(similarity, 2)
        })


# --------------------------------------------------
# 6. IDENTIFY RECORDS WITH STRUCTURAL ISSUES
# --------------------------------------------------

structurally_flagged_ids = set()

for issue in structural_issues:
    ids = issue["geonameid"].split(";")

    structurally_flagged_ids.update(
        geoname_id.strip()
        for geoname_id in ids
    )


# --------------------------------------------------
# 7. UNFLAGGED RECORDS
# --------------------------------------------------

unflagged = [
    {
        k: v
        for k, v in r.items()
        if k not in (
            "lat",
            "lon",
            "normalized_name",
            "coordinates_valid"
        )
    }
    for r in adm2
    if r["geonameid"] not in structurally_flagged_ids
]


# --------------------------------------------------
# 8. STATE SUMMARY
# --------------------------------------------------

summary = []

for code, group in sorted(by_state.items()):
    summary.append({
        "admin1_code": code,
        "state": group[0]["state"],
        "adm2_count": len(group)
    })


# --------------------------------------------------
# 9. EXPORT REPORTS
# --------------------------------------------------

write_csv(
    "structural_issues.csv",
    structural_issues
)

write_csv(
    "pair_review.csv",
    pair_reviews
)

write_csv(
    "nearby_pairs.csv",
    nearby_pairs
)

write_csv(
    "unflagged_records.csv",
    unflagged
)

write_csv(
    "state_summary.csv",
    summary
)

write_csv(
    "cross_state_name_matches.csv",
    cross_state
)


# --------------------------------------------------
# 10. VALIDATION SUMMARY
# --------------------------------------------------

print("\n========== CLIMORA LOCATION VALIDATION V2 ==========")

print(f"ADM1 areas found: {len(adm1)}")
print(f"ADM2 records inspected: {len(adm2)}")
print(f"Structural issue rows: {len(structural_issues)}")
print(f"Unique records with structural issues: {len(structurally_flagged_ids)}")
print(f"Unique nearby pairs: {len(nearby_pairs)}")
print(f"Name-pair reviews: {len(pair_reviews)}")
print(f"Cross-state name matches: {len(cross_state)}")
print(f"Unflagged records: {len(unflagged)}")

print(f"\nReports saved to: {OUTPUT.resolve()}")

print("\nADM2 count by state:")

for row in summary:
    print(
        f"{row['state']}: {row['adm2_count']}"
    )

print("\nNote: These checks identify records for review.")
print("They do not confirm official LGA boundaries or duplicates.")
