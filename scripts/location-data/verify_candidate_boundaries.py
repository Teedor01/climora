import geopandas as gpd
import pandas as pd
import re
import unicodedata
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[1]
DATA_DIR = PROJECT_ROOT / "research" / "location-data"

BOUNDARY_FILE = DATA_DIR / "official-boundaries" / "nga_admin2.shp"
OUTPUT_DIR = BASE_DIR / "validation-reports-v2"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE = OUTPUT_DIR / "boundary_name_verification.csv"

candidates = [
    ("Abia", "Isiala Ngwa North", "7932087", "9485480"),
    ("Kebbi", "Yauri", "7730013", "9492098"),
    ("Lagos", "Ifako-Ijaye", "7910346", "9485475"),
    ("Lagos", "Oshodi-Isolo", "7910352", "9485473"),
    ("Abia", "Isiala Ngwa South", "7730382", "9485481"),
    ("Rivers", "Ogu/Bolo", "7730136", "9485477"),
    ("Benue", "Makurdi", "7932059", "9485482"),
    ("Imo", "Mbaitoli", "7729953", "9485478"),
    ("Kebbi", "Koko-Besse", "7873915", "9485472"),
    ("Yobe", "Bursari", "7730050", "9485484"),
]


def normalize(value):
    if pd.isna(value):
        return ""

    value = unicodedata.normalize("NFKD", str(value))
    value = value.encode("ascii", "ignore").decode("ascii")
    value = value.lower()
    value = value.replace("&", "and")
    value = re.sub(r"\blocal government area\b", "", value)
    value = re.sub(r"[^a-z0-9]", "", value)

    return value


def main():
    if not BOUNDARY_FILE.exists():
        raise FileNotFoundError(BOUNDARY_FILE)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    boundaries = gpd.read_file(BOUNDARY_FILE)

    print("Boundary polygons loaded:", len(boundaries))
    print("Checking candidate LGAs...\n")

    results = []

    for state, lga, preferred_id, alternate_id in candidates:
        state_matches = boundaries[
            boundaries["adm1_name"].apply(normalize) == normalize(state)
        ]

        target = normalize(lga)

        matches = state_matches[state_matches["adm2_name"].apply(normalize) == target]

        if matches.empty:
            results.append(
                {
                    "state": state,
                    "candidate_lga": lga,
                    "preferred_geonames_id": preferred_id,
                    "alternate_geonames_id": alternate_id,
                    "boundary_lga_name": "",
                    "boundary_lga_code": "",
                    "boundary_source_id": "",
                    "area_sqkm": "",
                    "result": "NO_EXACT_NAME_MATCH",
                }
            )

            print(f"[NOT FOUND] {state}: {lga}")
            continue

        for _, row in matches.iterrows():
            results.append(
                {
                    "state": state,
                    "candidate_lga": lga,
                    "preferred_geonames_id": preferred_id,
                    "alternate_geonames_id": alternate_id,
                    "boundary_lga_name": row["adm2_name"],
                    "boundary_lga_code": row["adm2_pcode"],
                    "boundary_source_id": row["adm2_srcid"],
                    "area_sqkm": row["area_sqkm"],
                    "result": "EXACT_NAME_MATCH",
                }
            )

            print(
                f"[MATCH] {state}: {lga} -> "
                f"{row['adm2_name']} "
                f"({row['adm2_pcode']})"
            )

    report = pd.DataFrame(results)
    report.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    print("\n========== VERIFICATION SUMMARY ==========")
    print("Candidate pairs:", len(candidates))
    print("Exact name matches:", (report["result"] == "EXACT_NAME_MATCH").sum())
    print("Unmatched candidates:", (report["result"] == "NO_EXACT_NAME_MATCH").sum())
    print("Report saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
