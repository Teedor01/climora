import geopandas as gpd
import pandas as pd
from shapely.geometry import Point
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[1]
DATA_DIR = PROJECT_ROOT / "research" / "location-data"

BOUNDARY_FILE = DATA_DIR / "official-boundaries" / "nga_admin2.shp"
OUTPUT_DIR = BASE_DIR / "validation-reports-v2"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE = OUTPUT_DIR / "outside_coordinate_investigation.csv"

# Coordinates are longitude, latitude.
exceptions = [
    {
        "state": "Abia",
        "lga": "Isiala Ngwa North",
        "record_id": "9485480",
        "latitude": 5.40305,
        "longitude": 7.41986,
        "expected_code": "NGA.001.006",
    },
    {
        "state": "Kebbi",
        "lga": "Yauri",
        "record_id": "9492098",
        "latitude": 11.0214,
        "longitude": 4.51491,
        "expected_code": "NGA.022.020",
    },
    {
        "state": "Abia",
        "lga": "Isiala Ngwa South",
        "record_id": "9485481",
        "latitude": 5.32707,
        "longitude": 7.39233,
        "expected_code": "NGA.001.007",
    },
]


def main():
    if not BOUNDARY_FILE.exists():
        raise FileNotFoundError(f"Boundary file not found: {BOUNDARY_FILE}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    boundaries = gpd.read_file(BOUNDARY_FILE)

    # Use a projected CRS for distance calculations.
    projected = boundaries.to_crs("EPSG:32632")

    print("Boundary polygons loaded:", len(boundaries))
    print("Investigating outside coordinates...\n")

    results = []

    for item in exceptions:
        point = Point(item["longitude"], item["latitude"])

        point_gdf = gpd.GeoDataFrame([{"geometry": point}], crs="EPSG:4326")

        point_projected = point_gdf.to_crs("EPSG:32632").geometry.iloc[0]

        expected = projected[projected["adm2_pcode"] == item["expected_code"]]

        if expected.empty:
            print(f"[EXPECTED BOUNDARY NOT FOUND] " f"{item['state']} - {item['lga']}")
            continue

        expected_polygon = expected.geometry.iloc[0]

        # Distance to expected LGA boundary/polygon.
        expected_distance_km = point_projected.distance(expected_polygon) / 1000

        # Find every polygon containing the point.
        containing = boundaries[boundaries.geometry.covers(point)]

        if not containing.empty:
            for _, row in containing.iterrows():
                status = (
                    "EXPECTED_LGA"
                    if row["adm2_pcode"] == item["expected_code"]
                    else "DIFFERENT_LGA"
                )

                results.append(
                    {
                        "state": item["state"],
                        "candidate_lga": item["lga"],
                        "record_id": item["record_id"],
                        "latitude": item["latitude"],
                        "longitude": item["longitude"],
                        "expected_boundary": item["expected_code"],
                        "actual_lga": row["adm2_name"],
                        "actual_state": row["adm1_name"],
                        "actual_boundary": row["adm2_pcode"],
                        "distance_from_expected_km": round(expected_distance_km, 3),
                        "status": status,
                    }
                )

                print(
                    f"[{status}] {item['record_id']} -> "
                    f"{row['adm1_name']} / {row['adm2_name']}"
                )
        else:
            # Find the nearest polygon.
            distances = projected.geometry.distance(point_projected)

            nearest_index = distances.idxmin()
            nearest = projected.loc[nearest_index]

            nearest_distance_km = distances.loc[nearest_index] / 1000

            results.append(
                {
                    "state": item["state"],
                    "candidate_lga": item["lga"],
                    "record_id": item["record_id"],
                    "latitude": item["latitude"],
                    "longitude": item["longitude"],
                    "expected_boundary": item["expected_code"],
                    "actual_lga": "",
                    "actual_state": "",
                    "actual_boundary": "",
                    "distance_from_expected_km": round(expected_distance_km, 3),
                    "status": "OUTSIDE_ALL_POLYGONS",
                    "nearest_lga": nearest["adm2_name"],
                    "nearest_state": nearest["adm1_name"],
                    "nearest_boundary": nearest["adm2_pcode"],
                    "nearest_distance_km": round(nearest_distance_km, 3),
                }
            )

            print(f"[OUTSIDE ALL POLYGONS] {item['record_id']}")
            print(f"  Expected LGA distance: " f"{expected_distance_km:.3f} km")
            print(f"  Nearest LGA: {nearest['adm1_name']} / " f"{nearest['adm2_name']}")
            print(f"  Nearest boundary distance: " f"{nearest_distance_km:.3f} km")

    report = pd.DataFrame(results)

    report.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    print("\n========== INVESTIGATION SUMMARY ==========")
    print("Coordinates investigated:", len(exceptions))
    print("Results generated:", len(report))
    print("Report saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
