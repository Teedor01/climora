"""Collect daily weather rows. Stays off until locations.csv is filled."""
import argparse
import json
import sys
from datetime import date, datetime, timedelta, timezone

from . import api, features
from .common import FEATURES, ML, WEATHER_COLUMNS, load_config, read_csv, write_csv

LOCATION_COLUMNS = ["location_id", "name", "latitude", "longitude", "climate_zone", "climate_zone_source"]


def load_locations(path):
    if not path.exists():
        write_csv(path, LOCATION_COLUMNS, [])
    rows = read_csv(path)
    if not rows:
        raise SystemExit(f"Collection is off: {path} has no locations. The team must fill it.")
    seen = set()
    for row in rows:
        blank = [c for c in LOCATION_COLUMNS if not row.get(c)]
        if blank:
            raise SystemExit(f"locations.csv: {row.get('location_id')!r} is missing {blank}")
        if row["location_id"] in seen:
            raise SystemExit(f"locations.csv: duplicate location_id {row['location_id']}")
        seen.add(row["location_id"])
        if not (4 <= float(row["latitude"]) <= 14 and 2.5 <= float(row["longitude"]) <= 15):
            raise SystemExit(f"locations.csv: {row['location_id']} is outside Nigeria's rough bounds")
    return rows


def chunks(start, end, size=365):
    while start <= end:
        stop = min(end, start + timedelta(days=size - 1))
        yield start, stop
        start = stop + timedelta(days=1)


def lagos_today():
    return (datetime.now(timezone.utc) + timedelta(hours=1)).date()


def collect(root=ML, get=api.http_get, refresh=False):
    config = load_config(root)
    locations = load_locations(root / "data/external/locations.csv")
    source, model = config["source"], config["model"]
    if source not in ("historical_forecast", "historical_weather"):
        raise SystemExit("source must be historical_forecast or historical_weather")
    if not config["start_date"] or not config["end_date"]:
        raise SystemExit("Set start_date and end_date in config.json (run the probe first).")
    start, end = date.fromisoformat(config["start_date"]), date.fromisoformat(config["end_date"])
    if start > end or end > lagos_today() - timedelta(days=2):
        raise SystemExit("Dates must be in order and end at least two days before today.")
    if not config["source_approved_by"]:
        print("WARNING: the weather source is provisional (not yet approved by Treasure).")

    rows, rejected = [], []
    for location in locations:
        for first, last in chunks(start, end):
            after = last + timedelta(days=1)  # needed for preceding-hour values
            url = api.build_url(source, location["latitude"], location["longitude"],
                                first, after, features.VARIABLES, model)
            payload = api.fetch(
                url, root / "data/raw" / source / location["location_id"],
                root / "data/state/usage.json",
                api.call_weight((after - first).days + 1, len(features.VARIABLES)),
                get=get, refresh=refresh)
            table = features.hourly_table(payload, rejected)
            day = first
            while day <= last:
                rows.append({
                    "row_id": f"{location['location_id']}_{day.isoformat()}",
                    "date": day.isoformat(), "location_id": location["location_id"],
                    **features.daily_features(table, day),
                    "climate_zone": location["climate_zone"],
                    "data_source": f"open-meteo:{source}:{'best_match_default' if model == 'best_match' else model}", "data_kind": "modelled",
                })
                day += timedelta(days=1)

    write_csv(root / "data/interim/weather_daily.csv", WEATHER_COLUMNS, rows)
    missing = {c: sum(r[c] == "" for r in rows) for c in FEATURES}
    report = {"rows": len(rows), "start_date": str(start), "end_date": str(end),
              "missing": missing, "implausible_values": rejected,
              "credit": "Weather data by Open-Meteo.com (CC BY 4.0)"}
    (root / "data/interim/collection_report.json").write_text(json.dumps(report, indent=2))
    print(f"{len(rows)} rows, {start} to {end}")
    for column, count in missing.items():
        print(f"  missing {column}: {count}")
    if rows and missing["rain_prob_max_pct"] > len(rows) / 2:
        print("WARNING: rain_prob_max_pct is mostly blank. It has NOT been dropped; tell the team.")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="ignore saved raw responses")
    try:
        collect(refresh=parser.parse_args().refresh)
    except (api.ApiError, ValueError) as error:
        sys.exit(f"Stopped: {error}")
