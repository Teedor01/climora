import csv
import math
import re
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

SOURCE = Path("NG/NG.txt")
OUTPUT = Path("validation-reports")
OUTPUT.mkdir(exist_ok=True)

FIELDS = [
    "geonameid", "name", "asciiname", "alternatenames",
    "latitude", "longitude", "feature_class", "feature_code",
    "country_code", "cc2", "admin1_code", "admin2_code",
    "admin3_code", "admin4_code", "population", "elevation",
    "dem", "timezone", "modification_date"
]

def normalize(value):
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(c for c in value if not unicodedata.combining(c))
    value = value.lower().replace("&", " and ")
    value = re.sub(r"\b(local government area|lga)\b", "", value)
    return re.sub(r"[^a-z0-9]", "", value)

def distance_km(a, b):
    lat1, lon1 = math.radians(a["lat"]), math.radians(a["lon"])
    lat2, lon2 = math.radians(b["lat"]), math.radians(b["lon"])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    x = math.sin(dlat / 2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2)**2
    return 6371 * 2 * math.asin(math.sqrt(x))

if not SOURCE.exists():
    raise SystemExit(f"Source file not found: {SOURCE}")

records = []
with SOURCE.open(encoding="utf-8") as file:
    reader = csv.reader(file, delimiter="\t")
    for row in reader:
        if len(row) != len(FIELDS):
            continue
        record = dict(zip(FIELDS, row))
        if record["country_code"] == "NG" and record["feature_class"] == "A":
            records.append(record)

adm1 = {
    r["admin1_code"]: r["name"]
    for r in records if r["feature_code"] == "ADM1"
}
adm2 = [r for r in records if r["feature_code"] == "ADM2"]

for r in adm2:
    r["state"] = adm1.get(r["admin1_code"], "UNKNOWN STATE")
    r["lat"] = float(r["latitude"])
    r["lon"] = float(r["longitude"])
    r["normalized_name"] = normalize(r["name"])

issues = []
valid = []
seen_codes = defaultdict(list)
seen_names = defaultdict(list)
by_state = defaultdict(list)

def flag(record, issue, details=""):
    issues.append({
        "geonameid": record["geonameid"],
        "name": record["name"],
        "state": record["state"],
        "admin1_code": record["admin1_code"],
        "admin2_code": record["admin2_code"],
        "latitude": record["latitude"],
        "longitude": record["longitude"],
        "issue": issue,
        "details": details
    })

for r in adm2:
    by_state[r["admin1_code"]].append(r)

    if not r["admin1_code"] or not r["admin2_code"]:
        flag(r, "MISSING_ADMIN_CODE")

    if not r["name"].strip():
        flag(r, "MISSING_NAME")

    if not (-90 <= r["lat"] <= 90 and -180 <= r["lon"] <= 180):
        flag(r, "INVALID_COORDINATES")

    seen_codes[r["admin2_code"]].append(r)
    seen_names[(r["admin1_code"], r["normalized_name"])].append(r)

for code, group in seen_codes.items():
    if code and len(group) > 1:
        for r in group:
            flag(r, "DUPLICATE_ADMIN2_CODE",
                 "Shared code with: " + "; ".join(
                     x["name"] for x in group if x != r
                 ))

for key, group in seen_names.items():
    if key[1] and len(group) > 1:
        for r in group:
            flag(r, "DUPLICATE_NAME_WITHIN_STATE",
                 "Same normalized name as: " + "; ".join(
                     x["name"] for x in group if x != r
                 ))

# Similar names and nearby coordinates within the same state
for state_code, group in by_state.items():
    for i, a in enumerate(group):
        for b in group[i + 1:]:
            similarity = SequenceMatcher(
                None, a["normalized_name"], b["normalized_name"]
            ).ratio()
            distance = distance_km(a, b)

            if similarity >= 0.75:
                flag(a, "SIMILAR_NAME",
                     f"{b['name']} (similarity {similarity:.2f})")
                flag(b, "SIMILAR_NAME",
                     f"{a['name']} (similarity {similarity:.2f})")

            if distance <= 5:
                flag(a, "NEARBY_COORDINATES",
                     f"{b['name']} is {distance:.2f} km away")
                flag(b, "NEARBY_COORDINATES",
                     f"{a['name']} is {distance:.2f} km away")

# Exact or similar names across different states
cross_state = []
for i, a in enumerate(adm2):
    for b in adm2[i + 1:]:
        if a["admin1_code"] == b["admin1_code"]:
            continue
        similarity = SequenceMatcher(
            None, a["normalized_name"], b["normalized_name"]
        ).ratio()
        if similarity >= 0.90:
            cross_state.append({
                "name_1": a["name"], "state_1": a["state"],
                "id_1": a["geonameid"],
                "name_2": b["name"], "state_2": b["state"],
                "id_2": b["geonameid"],
                "similarity": round(similarity, 2)
            })

flagged_ids = {x["geonameid"] for x in issues}
valid = [
    {k: v for k, v in r.items()
     if k not in ("lat", "lon", "normalized_name")}
    for r in adm2 if r["geonameid"] not in flagged_ids
]

summary = []
for code, state_records in sorted(by_state.items()):
    summary.append({
        "admin1_code": code,
        "state": state_records[0]["state"],
        "adm2_count": len(state_records)
    })

def write_csv(filename, rows):
    if not rows:
        print(f"{filename}: no records")
        return
    with (OUTPUT / filename).open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

write_csv("flagged_records.csv", issues)
write_csv("valid_records.csv", valid)
write_csv("state_summary.csv", summary)
write_csv("cross_state_name_matches.csv", cross_state)

print("\n========== CLIMORA LOCATION VALIDATION ==========")
print(f"ADM1 areas found: {len(adm1)}")
print(f"ADM2 records inspected: {len(adm2)}")
print(f"Records flagged: {len(flagged_ids)}")
print(f"Records passing basic checks: {len(valid)}")
print(f"Cross-state name matches: {len(cross_state)}")
print(f"\nReports saved to: {OUTPUT.resolve()}")
print("\nADM2 count by state:")
for row in summary:
    print(f"{row['state']}: {row['adm2_count']}")
print("\nNote: Passing basic checks does not prove geographic accuracy.")
