"""Assign Köppen-Geiger climate zones and build the candidate location list.

Source: Rubel, Brugger, Haslinger and Auer (2017), Meteorologische Zeitschrift 26,
115-125, doi:10.1127/metz/2016/0816 (1986-2010 map), read through the kgcpy
package (pip install kgcpy). The choice of this classification for climate_zone
is PROPOSED and needs team approval.
"""
import csv

from .common import ML, read_csv, write_csv

SOURCE = ("PROPOSED: Koppen-Geiger 1986-2010, Rubel et al. 2017 "
          "(doi:10.1127/metz/2016/0816), via kgcpy 1.1.8")
COLUMNS = ["location_id", "name", "latitude", "longitude", "climate_zone", "climate_zone_source"]
CANDIDATES = [
    "Port-Harcourt", "Calabar Municipal", "Oredo", "Enugu North", "Ibadan North",
    "Akure South", "Ilorin West", "Lokoja", "Lafia", "Jos North", "Jalingo",
    "Gombe", "Bauchi", "Kaduna North", "Zaria", "Kano Municipal", "Dutse",
    "Katsina", "Gusau", "Birnin Kebbi", "Damaturu", "Nguru", "Maiduguri",
]
VALIDATION = ML.parent / "scripts/location-data/validation-reports-v2/all_record_boundary_validation.csv"


def main():
    from kgcpy import lookupCZ
    registry = ML / "data/external/locations.csv"
    rows = read_csv(registry)
    for row in rows:
        row["climate_zone"] = lookupCZ(float(row["latitude"]), float(row["longitude"]))
        row["climate_zone_source"] = SOURCE
    write_csv(registry, COLUMNS, rows)

    checked = {r["source_name"]: r for r in read_csv(VALIDATION)
               if r["assessment_status"] == "NAME_AND_SPATIAL_MATCH"}
    out = []
    for name in CANDIDATES:
        r = checked[name]  # a KeyError means the place failed boundary validation
        slug = name.lower().replace(" ", "-") + "-lga"
        out.append({
            "location_id": slug, "name": f"{name} LGA, {r['source_state'].removesuffix(' State')}",
            "latitude": r["latitude"], "longitude": r["longitude"],
            "climate_zone": lookupCZ(float(r["latitude"]), float(r["longitude"])),
            "climate_zone_source": SOURCE,
            "coordinate_source": f"GeoNames {r['geonames_id']} (CC BY 4.0); inside matching LGA boundary",
        })
    write_csv(ML / "data/external/locations_candidates.csv", [*COLUMNS, "coordinate_source"], out)
    print(f"{len(rows)} registry locations classified; {len(out)} candidates written")


if __name__ == "__main__":
    main()
