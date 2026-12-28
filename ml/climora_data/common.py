"""Paths, column names and CSV helpers shared by all commands."""
import csv
import json
from pathlib import Path

ML = Path(__file__).resolve().parents[1]

FEATURES = [
    "temp_min_c", "temp_max_c", "feels_like_max_c",
    "humidity_avg_pct", "humidity_max_pct", "uv_max",
    "rain_total_mm", "rain_max_hourly_mm", "rain_prob_max_pct",
    "wind_max_kmh", "gust_max_kmh", "climate_zone", "month",
]
WEATHER_COLUMNS = ["row_id", "date", "location_id", *FEATURES, "data_source", "data_kind"]
LABELS = [
    "hydrate", "heat_precaution", "seek_shade", "sun_protection",
    "suitable_clothing", "limit_outdoor_activity", "rain_wind_precaution",
]
ANSWER_COLUMNS = ["labeller_id", "guideline_version", "comment"]
SHEET_COLUMNS = [*WEATHER_COLUMNS, *LABELS, *ANSWER_COLUMNS, "review_status"]
RAW_LABEL_COLUMNS = ["row_id", *LABELS, *ANSWER_COLUMNS]
FINAL_LABEL_COLUMNS = [*RAW_LABEL_COLUMNS, "review_status"]


def load_config(root=ML):
    return json.loads((Path(root) / "config.json").read_text(encoding="utf-8-sig"))


def read_csv(path):
    # utf-8-sig accepts the byte-order mark that Excel and PowerShell add.
    if not Path(path).is_file():
        raise SystemExit(f"Not found: {path}\nAn earlier step creates this file; see the order in ml/README.md.")
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return [
            {k: (v or "").strip() for k, v in row.items() if k is not None}
            for row in csv.DictReader(handle)
        ]


def write_csv(path, columns, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
