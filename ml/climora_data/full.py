"""Build every complete location-day from preserved Historical Forecast responses.

Offline and deterministic. Writes unlabelled examples to data/interim/; it never
writes data/processed/dataset.csv, which only `annotation finalize` may do.
"""
import hashlib
import json
import math
import re
from collections import Counter
from datetime import date, timedelta
from urllib.parse import parse_qs, urlsplit

from . import features
from .common import ML, WEATHER_COLUMNS, read_csv, write_csv
from .build_from_probe import EXPECTED_HEADER

SOURCE = "historical_forecast"
DATA_SOURCE = "open-meteo:historical_forecast:best_match_default"
# Precipitation probability is absent from the archive before this date.
FIRST_DAY = date(2024, 4, 26)
NUMERIC = ["temp_min_c", "temp_max_c", "feels_like_max_c", "humidity_avg_pct",
           "humidity_max_pct", "uv_max", "rain_total_mm", "rain_max_hourly_mm",
           "rain_prob_max_pct", "wind_max_kmh", "gust_max_kmh"]
PROVENANCE = ["row_id", "location_id", "date", "source", "source_url", "request_latitude",
              "request_longitude", "returned_latitude", "returned_longitude", "timezone",
              "retrieved_at_utc", "http_status", "response_sha256", "response_file",
              "data_classification", "units", "forecast_issue_time", "forecast_lead_time"]
SPLIT = ["row_id", "time_split", "location_cluster", "iso_week_block"]
EXCLUSION = ["location_id", "date", "reason"]
# Proposed split (OD-28 is open): seven-day gaps separate the periods.
SPLITS = [("train", date(2024, 4, 26), date(2025, 12, 31)),
          ("validation", date(2026, 1, 8), date(2026, 6, 30)),
          ("test", date(2026, 7, 8), date(2099, 1, 1))]
UNITS = "temp=degC; humidity=%; uv=index; rain=mm; probability=%; wind=km/h"


def locations(root):
    rows = read_csv(root / "data/external/locations.csv")
    extra = root / "data/external/locations_candidates.csv"
    if extra.is_file():
        rows += read_csv(extra)
    ids = [r["location_id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate location_id across location files")
    for r in rows:
        if not (4 <= float(r["latitude"]) <= 14 and 2.5 <= float(r["longitude"]) <= 15):
            raise ValueError(f"{r['location_id']}: outside Nigeria's rough bounds")
        if not r["climate_zone"] or r["climate_zone"] == "unclassified":
            raise ValueError(f"{r['location_id']}: no climate zone; run climora_data.classify")
    return {r["location_id"]: r for r in rows}


def responses(folder, location):
    """Verified HTTP 200 responses whose request coordinates match the registry."""
    found, problems = [], []
    for meta_path in sorted(folder.glob("*.meta.json")):
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        url = urlsplit(meta["url"])
        if meta.get("http_status") != 200 or url.netloc != "historical-forecast-api.open-meteo.com":
            continue
        body = meta_path.parent / meta["body_file"]
        data = body.read_bytes()
        if hashlib.sha256(data).hexdigest() != meta["sha256"]:
            problems.append(f"{body.name}: hash mismatch")
            continue
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        if any(abs(float(q[k]) - float(location[k])) > 1e-4 for k in ("latitude", "longitude")):
            problems.append(f"{body.name}: request coordinates differ from registry")
            continue
        found.append((meta, q, body, json.loads(data)))
    return sorted(found, key=lambda f: f[0]["retrieved_at"]), problems


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (float(a["latitude"]), float(a["longitude"]),
                                            float(b["latitude"]), float(b["longitude"])))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def clusters(places, radius=100):
    """Single-linkage groups: places within `radius` km stay on one side of a location split."""
    group = {k: k for k in places}
    for a in sorted(places):
        for b in sorted(places):
            if group[a] != group[b] and km(places[a], places[b]) <= radius:
                old, new = max(group[a], group[b]), min(group[a], group[b])
                group = {k: new if v == old else v for k, v in group.items()}
    return group


def build(root=ML):
    places = locations(root)
    raw = root / "data/raw/historical_forecast-evidence"
    rows, provenance, exclusions, problems, without_data = [], [], [], [], []
    for loc, place in sorted(places.items()):
        found, bad = responses(raw / loc, place)
        problems += bad
        if not found:
            without_data.append(loc)
            continue
        days = {}
        for meta, query, body, payload in found:  # later retrievals win
            table = features.hourly_table(payload)
            day = date.fromisoformat(query["start_date"])
            last = date.fromisoformat(query["end_date"])
            while day < last:  # the final day only supplies preceding-hour values
                values = features.daily_features(table, day)
                missing = [c for c in NUMERIC if values[c] == ""]
                if not missing or day not in days:
                    days[day] = (values, missing, meta, query, body, payload)
                day += timedelta(days=1)
        for day, (values, missing, meta, query, body, payload) in sorted(days.items()):
            if day < FIRST_DAY:
                reason = "before 2024-04-26: precipitation probability not archived"
            elif missing:
                reason = "incomplete hourly data: " + " ".join(missing)
            else:
                reason = ""
            if reason:
                exclusions.append({"location_id": loc, "date": day.isoformat(), "reason": reason})
                continue
            row_id = f"{loc}_{day.isoformat()}"
            row = {k: "" for k in EXPECTED_HEADER}
            row.update({"row_id": row_id, "date": day.isoformat(), "location_id": loc, **values,
                        "climate_zone": place["climate_zone"], "data_source": DATA_SOURCE,
                        "data_kind": "modelled"})
            rows.append(row)
            provenance.append({
                "row_id": row_id, "location_id": loc, "date": day.isoformat(), "source": SOURCE,
                "source_url": meta["url"], "request_latitude": query["latitude"],
                "request_longitude": query["longitude"], "returned_latitude": payload["latitude"],
                "returned_longitude": payload["longitude"], "timezone": payload["timezone"],
                "retrieved_at_utc": meta["retrieved_at"], "http_status": meta["http_status"],
                "response_sha256": meta["sha256"],
                "response_file": body.relative_to(root).as_posix(),
                "data_classification": "modelled historical forecast (stitched series)",
                "units": UNITS, "forecast_issue_time": "not exposed by source",
                "forecast_lead_time": "not exposed by source"})
    rows.sort(key=lambda r: (r["location_id"], r["date"]))
    group = clusters({k: v for k, v in places.items() if k not in without_data})
    splits = []
    for r in rows:
        day = date.fromisoformat(r["date"])
        name = next((n for n, a, b in SPLITS if a <= day <= b), "gap")
        year, week, _ = day.isocalendar()
        splits.append({"row_id": r["row_id"], "time_split": name,
                       "location_cluster": group[r["location_id"]],
                       "iso_week_block": f"{year}-W{week:02d}"})
    interim = root / "data/interim"
    write_csv(interim / "weather_examples.csv", EXPECTED_HEADER, rows)
    write_csv(interim / "weather_provenance.csv", PROVENANCE,
              sorted(provenance, key=lambda r: r["row_id"]))
    write_csv(interim / "split_metadata.csv", SPLIT, splits)
    write_csv(interim / "exclusions.csv", EXCLUSION, exclusions)
    info = {"rows": len(rows),
            "sha256": hashlib.sha256((interim / "weather_examples.csv").read_bytes()).hexdigest(),
            "per_location": dict(Counter(r["location_id"] for r in rows)),
            "excluded_days": len(exclusions), "locations_without_data": without_data,
            "source_problems": problems}
    (interim / "weather_examples_info.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    return info


if __name__ == "__main__":
    info = build()
    print(json.dumps({k: v for k, v in info.items() if k != "locations_without_data"}, indent=2))
    print(f"{len(info['locations_without_data'])} candidate locations have no saved data yet")
