"""Build an annotation pilot from preserved Open-Meteo Historical Forecast responses.

This is a deterministic processor, not a live collector. Raw response bodies and
sidecar metadata are preserved under ml/data/raw/historical_forecast-evidence/.
"""
import csv
import json
import random
import re
from collections import Counter
from datetime import date, datetime
from pathlib import Path

from .features import VARIABLES, hourly_table, daily_features

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/historical_forecast-evidence"
OUTPUT = ROOT / "data/interim/pilot_v0.2.0_dataset.csv"
TRACKING = ROOT / "data/interim/annotation_tracking.csv"
REPORT = ROOT / "data/processed/dataset_quality_report.md"
EXPECTED_HEADER = [
    "row_id","date","location_id","temp_min_c","temp_max_c","feels_like_max_c",
    "humidity_avg_pct","humidity_max_pct","uv_max","rain_total_mm",
    "rain_max_hourly_mm","rain_prob_max_pct","wind_max_kmh","gust_max_kmh",
    "climate_zone","month","data_source","data_kind","hydrate","heat_precaution",
    "seek_shade","sun_protection","suitable_clothing","limit_outdoor_activity",
    "rain_wind_precaution","labeller_id","guideline_version","comment","review_status"
]
LABELS = [
    "hydrate","heat_precaution","seek_shade","sun_protection",
    "suitable_clothing","limit_outdoor_activity","rain_wind_precaution"
]
LOCATIONS = {
    "abuja": ("Abuja", 9.0765, 7.3986),
    "akaka-remo-ogun": ("Akaka-Remo, Ogun", 6.9244, 3.7184),
    "awomukwu-abia": ("Awomukwu, Abia", 5.3779, 7.5993),
    "lagos": ("Lagos", 6.5244, 3.3792),
    "mkpanak-ibeno-akwa-ibom": ("Mkpanak, Ibeno, Akwa Ibom", 4.5343, 7.6721),
    "okopedi-okobo-akwa-ibom": ("Okopedi, Okobo, Akwa Ibom", 4.7452, 8.2087),
}
# Each location has all twelve months in 2025 plus selected 2026 months.
EXTRA_2026_MONTHS = (1, 4, 7, 10, 12)
COUNTS = {
    "abuja": 17, "akaka-remo-ogun": 17, "awomukwu-abia": 17,
    "lagos": 17, "mkpanak-ibeno-akwa-ibom": 16, "okopedi-okobo-akwa-ibom": 16,
}


def _metadata():
    result = {}
    for meta_path in RAW.rglob("*.meta.json"):
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            body = meta_path.parent / meta["body_file"]
            match = re.search(r"start_date=([^&]+)&end_date=([^&]+)", meta["url"])
            if not body.exists() or not match or "historical-forecast-api.open-meteo.com" not in meta["url"]:
                continue
            period = (match.group(1), match.group(2))
            key = (meta_path.parent.name, period)
            old = result.get(key)
            if old is None or meta.get("retrieved_at", "") > old[0].get("retrieved_at", ""):
                result[key] = (meta, body)
        except (KeyError, ValueError, OSError):
            continue
    return result


def _load_tables():
    meta = _metadata()
    tables, provenance = {}, {}
    for loc in LOCATIONS:
        for year, period in [
            (2025, ("2024-12-31", "2025-12-30")),
            (2026, ("2025-12-31", "2026-12-26")),
        ]:
            item = meta.get((loc, period))
            if item is None:
                continue
            m, body_path = item
            payload = json.loads(body_path.read_text(encoding="utf-8"))
            if payload.get("timezone") != "Africa/Lagos" or payload.get("utc_offset_seconds") != 3600:
                continue
            hourly = payload.get("hourly", {})
            if any(v not in hourly for v in VARIABLES):
                continue
            table = hourly_table(payload)
            tables[(loc, year)] = table
            provenance[(loc, year)] = {
                "url": m["url"], "retrieved_at": m["retrieved_at"],
                "http_status": m.get("http_status"), "sha256": m.get("sha256"),
                "response_file": str(body_path.relative_to(ROOT)),
                "request_latitude": float(re.search(r"latitude=([^&]+)", m["url"]).group(1)),
                "request_longitude": float(re.search(r"longitude=([^&]+)", m["url"]).group(1)),
                "returned_latitude": payload.get("latitude"),
                "returned_longitude": payload.get("longitude"),
            }
    return tables, provenance


def _candidate_dates(year, month):
    import calendar
    last = calendar.monthrange(year, month)[1]
    return [date(year, month, day) for day in range(2, last)]


def select_dates(loc, tables):
    rng = random.Random(4200 + sum(ord(c) for c in loc))
    desired = COUNTS[loc]
    strata = [(2025, m) for m in range(1, 13)] + [(2026, m) for m in EXTRA_2026_MONTHS]
    chosen = []
    for year, month in strata:
        table = tables.get((loc, year))
        if table is None:
            continue
        candidates = _candidate_dates(year, month)
        rng.shuffle(candidates)
        for day in candidates:
            try:
                feat = daily_features(table, day)
            except (KeyError, ValueError):
                continue
            if all(feat.get(k) != "" for k in (
                "temp_min_c","temp_max_c","feels_like_max_c","humidity_avg_pct",
                "humidity_max_pct","uv_max","rain_total_mm","rain_max_hourly_mm",
                "rain_prob_max_pct","wind_max_kmh","gust_max_kmh"
            )):
                chosen.append((day, feat, year))
                break
        if len(chosen) >= desired:
            break
    if len(chosen) < desired:
        # Fill remaining slots from any unused complete dates in the available years.
        used = {x[0] for x in chosen}
        pool = []
        for year in (2025, 2026):
            table = tables.get((loc, year))
            if not table:
                continue
            for month in range(1, 13):
                for day in _candidate_dates(year, month):
                    if day in used:
                        continue
                    feat = daily_features(table, day)
                    if all(feat.get(k) != "" for k in (
                        "temp_min_c","temp_max_c","feels_like_max_c","humidity_avg_pct",
                        "humidity_max_pct","uv_max","rain_total_mm","rain_max_hourly_mm",
                        "rain_prob_max_pct","wind_max_kmh","gust_max_kmh"
                    )):
                        pool.append((day, feat, year))
        rng.shuffle(pool)
        chosen.extend(pool[:desired-len(chosen)])
    return sorted(chosen[:desired], key=lambda x: x[0])


def build():
    # The original template file was absent from the supplied archive. A
    # header-only template was reconstructed from the existing dataset.csv
    # header; both are checked against the known previous-pipeline schema.
    template_path = ROOT / "data/templates/labelling_sheet_template.csv"
    for schema_path in (template_path, OUTPUT):
        if schema_path.exists():
            with schema_path.open(newline="", encoding="utf-8") as f:
                existing_header = next(csv.reader(f))
            if existing_header != EXPECTED_HEADER:
                raise ValueError(f"Schema header mismatch: {schema_path}")
    tables, provenance = _load_tables()
    rows, provenance_rows = [], []
    for loc, (name, lat, lon) in LOCATIONS.items():
        selected = select_dates(loc, tables)
        for day, feat, year in selected:
            source = provenance[(loc, year)]
            row = {k: "" for k in EXPECTED_HEADER}
            row.update({
                "row_id": f"{loc}_{day.isoformat()}",
                "date": day.isoformat(),
                "location_id": loc,
                **feat,
                "climate_zone": "unclassified",
                "data_source": "open-meteo:historical_forecast:best_match_default",
                "data_kind": "modelled",
            })
            rows.append(row)
            provenance_rows.append({
                "row_id": row["row_id"], "location_id": loc, "date": day.isoformat(),
                "request_latitude": source["request_latitude"],
                "request_longitude": source["request_longitude"],
                "returned_grid_latitude": source["returned_latitude"],
                "returned_grid_longitude": source["returned_longitude"],
                "source_url": source["url"], "retrieved_at_utc": source["retrieved_at"],
                "http_status": source["http_status"], "response_sha256": source["sha256"],
                "response_file": source["response_file"],
                "data_kind": "modelled_historical_forecast_stitched_timeseries",
                "forecast_issue_time": "", "forecast_lead_time": "",
            })
    rows.sort(key=lambda r: (r["date"], r["location_id"]))
    with OUTPUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=EXPECTED_HEADER)
        w.writeheader()
        w.writerows(rows)
    with TRACKING.open("w", newline="", encoding="utf-8") as f:
        fields = ["row_id","annotation_status","annotator_1_id","annotator_2_id",
                  "annotation_1_submitted_at","annotation_2_submitted_at",
                  "agreement_measured_at","disagreement_status","third_reviewer_id",
                  "final_status","notes"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({"row_id":r["row_id"],"annotation_status":"awaiting_two_independent_annotations"})
    prov_path = ROOT / "data/interim/row_provenance.csv"
    with prov_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(provenance_rows[0]) if provenance_rows else [])
        if provenance_rows:
            w.writeheader(); w.writerows(provenance_rows)
    return rows, provenance_rows


if __name__ == "__main__":
    rows, provenance = build()
    print(f"wrote {len(rows)} annotation-ready weather rows; {len(provenance)} provenance rows")
