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
OUTPUT_FILE = OUTPUT_DIR / "coordinate_verification.csv"

# GeoNames coordinates: latitude, longitude
candidates = [
    {
        "state": "Abia",
        "lga": "Isiala Ngwa North",
        "preferred_id": "7932087",
        "preferred_lat": 5.26783,
        "preferred_lon": 7.39057,
        "alternate_id": "9485480",
        "alternate_lat": 5.40305,
        "alternate_lon": 7.41986,
        "boundary_code": "NGA.001.006",
    },
    {
        "state": "Kebbi",
        "lga": "Yauri",
        "preferred_id": "7730013",
        "preferred_lat": 10.77643,
        "preferred_lon": 4.74197,
        "alternate_id": "9492098",
        "alternate_lat": 11.0214,
        "alternate_lon": 4.51491,
        "boundary_code": "NGA.022.020",
    },
    {
        "state": "Lagos",
        "lga": "Ifako-Ijaiye",
        "preferred_id": "7910346",
        "preferred_lat": 6.65822,
        "preferred_lon": 3.31231,
        "alternate_id": "9485475",
        "alternate_lat": 6.66503,
        "alternate_lon": 3.30279,
        "boundary_code": "NGA.025.010",
    },
    {
        "state": "Lagos",
        "lga": "Oshodi-Isolo",
        "preferred_id": "7910352",
        "preferred_lat": 6.55923,
        "preferred_lon": 3.30242,
        "alternate_id": "9485473",
        "alternate_lat": 6.56068,
        "alternate_lon": 3.33531,
        "boundary_code": "NGA.025.018",
    },
    {
        "state": "Abia",
        "lga": "Isiala Ngwa South",
        "preferred_id": "7730382",
        "preferred_lat": 5.36241,
        "preferred_lon": 7.39998,
        "alternate_id": "9485481",
        "alternate_lat": 5.32707,
        "alternate_lon": 7.39233,
        "boundary_code": "NGA.001.007",
    },
    {
        "state": "Rivers",
        "lga": "Ogu/Bolo",
        "preferred_id": "7730136",
        "preferred_lat": 4.64774,
        "preferred_lon": 7.18648,
        "alternate_id": "9485477",
        "alternate_lat": 4.66943,
        "alternate_lon": 7.20268,
        "boundary_code": "NGA.033.017",
    },
    {
        "state": "Benue",
        "lga": "Makurdi",
        "preferred_id": "7932059",
        "preferred_lat": 7.7042,
        "preferred_lon": 8.53588,
        "alternate_id": "9485482",
        "alternate_lat": 7.73753,
        "alternate_lon": 8.52296,
        "boundary_code": "NGA.007.013",
    },
    {
        "state": "Imo",
        "lga": "Mbaitoli",
        "preferred_id": "7729953",
        "preferred_lat": 5.58953,
        "preferred_lon": 7.03938,
        "alternate_id": "9485478",
        "alternate_lat": 5.58998,
        "alternate_lon": 7.02124,
        "boundary_code": "NGA.017.011",
    },
    {
        "state": "Kebbi",
        "lga": "Koko-Besse",
        "preferred_id": "7873915",
        "preferred_lat": 11.45855,
        "preferred_lon": 4.43782,
        "alternate_id": "9485472",
        "alternate_lat": 11.48762,
        "alternate_lon": 4.42445,
        "boundary_code": "NGA.022.013",
    },
    {
        "state": "Yobe",
        "lga": "Bursari",
        "preferred_id": "7730050",
        "preferred_lat": 12.69929,
        "preferred_lon": 11.42578,
        "alternate_id": "9485484",
        "alternate_lat": 12.71578,
        "alternate_lon": 11.41272,
        "boundary_code": "NGA.036.002",
    },
]


def main():
    if not BOUNDARY_FILE.exists():
        raise FileNotFoundError(f"Boundary file not found: {BOUNDARY_FILE}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    boundaries = gpd.read_file(BOUNDARY_FILE)

    print("Boundary polygons loaded:", len(boundaries))
    print("Checking candidate coordinates...\n")

    results = []

    for item in candidates:
        boundary = boundaries[boundaries["adm2_pcode"] == item["boundary_code"]]

        if boundary.empty:
            print(f"[BOUNDARY NOT FOUND] " f"{item['state']}: {item['lga']}")
            results.append(
                {
                    "state": item["state"],
                    "lga": item["lga"],
                    "preferred_id": item["preferred_id"],
                    "alternate_id": item["alternate_id"],
                    "boundary_code": item["boundary_code"],
                    "preferred_inside": "",
                    "alternate_inside": "",
                    "both_inside": "",
                    "distance_km": "",
                    "result": "BOUNDARY_NOT_FOUND",
                }
            )
            continue

        polygon = boundary.geometry.iloc[0]

        preferred_point = Point(item["preferred_lon"], item["preferred_lat"])

        alternate_point = Point(item["alternate_lon"], item["alternate_lat"])

        preferred_inside = polygon.covers(preferred_point)
        alternate_inside = polygon.covers(alternate_point)

        # Calculate distance using a projected CRS in metres.
        points = gpd.GeoSeries(
            [preferred_point, alternate_point], crs="EPSG:4326"
        ).to_crs("EPSG:32632")

        distance_km = points.iloc[0].distance(points.iloc[1]) / 1000

        both_inside = preferred_inside and alternate_inside

        if both_inside:
            result = "BOTH_POINTS_INSIDE"
        elif preferred_inside or alternate_inside:
            result = "ONE_POINT_OUTSIDE"
        else:
            result = "BOTH_POINTS_OUTSIDE"

        results.append(
            {
                "state": item["state"],
                "lga": item["lga"],
                "preferred_id": item["preferred_id"],
                "alternate_id": item["alternate_id"],
                "boundary_code": item["boundary_code"],
                "preferred_inside": preferred_inside,
                "alternate_inside": alternate_inside,
                "both_inside": both_inside,
                "distance_km": round(distance_km, 3),
                "result": result,
            }
        )

        print(f"{item['state']} - {item['lga']}")
        print(
            f"  Preferred ID {item['preferred_id']}: "
            f"{'INSIDE' if preferred_inside else 'OUTSIDE'}"
        )
        print(
            f"  Alternate ID {item['alternate_id']}: "
            f"{'INSIDE' if alternate_inside else 'OUTSIDE'}"
        )
        print(f"  Distance: {distance_km:.3f} km")
        print(f"  Result: {result}\n")

    report = pd.DataFrame(results)
    report.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    print("========== VERIFICATION SUMMARY ==========")
    print("Candidate pairs:", len(candidates))
    print("Both points inside:", (report["result"] == "BOTH_POINTS_INSIDE").sum())
    print("One point outside:", (report["result"] == "ONE_POINT_OUTSIDE").sum())
    print("Both points outside:", (report["result"] == "BOTH_POINTS_OUTSIDE").sum())
    print("Report saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
