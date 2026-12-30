"""Quality checks for the real annotation pilot CSV."""
import csv
from datetime import date
from pathlib import Path

from .build_from_probe import EXPECTED_HEADER, LABELS, OUTPUT, ROOT

FEATURES = [
    "temp_min_c","temp_max_c","feels_like_max_c","humidity_avg_pct",
    "humidity_max_pct","uv_max","rain_total_mm","rain_max_hourly_mm",
    "rain_prob_max_pct","wind_max_kmh","gust_max_kmh"
]
BOUNDS = {
    "temp_min_c":(-60,60),"temp_max_c":(-60,60),"feels_like_max_c":(-60,80),
    "humidity_avg_pct":(0,100),"humidity_max_pct":(0,100),"uv_max":(0,20),
    "rain_total_mm":(0,300*24),"rain_max_hourly_mm":(0,300),
    "rain_prob_max_pct":(0,100),"wind_max_kmh":(0,300),"gust_max_kmh":(0,300)
}

def check(path=OUTPUT):
    with Path(path).open(newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        header=reader.fieldnames
        rows=list(reader)
    errors=[]
    if header != EXPECTED_HEADER: errors.append("template header/order mismatch")
    seen=set()
    for i,r in enumerate(rows, start=2):
        key=(r["location_id"],r["date"])
        if key in seen: errors.append(f"duplicate location-day at CSV line {i}")
        seen.add(key)
        try: date.fromisoformat(r["date"])
        except ValueError: errors.append(f"invalid ISO date at CSV line {i}")
        if r["row_id"] != f'{r["location_id"]}_{r["date"]}':
            errors.append(f"row_id mismatch at CSV line {i}")
        if r["data_kind"] != "modelled":
            errors.append(f"unexpected data_kind at CSV line {i}")
        for c in FEATURES:
            if r[c] == "":
                errors.append(f"missing {c} at CSV line {i}")
                continue
            try: v=float(r[c])
            except ValueError:
                errors.append(f"nonnumeric {c} at CSV line {i}"); continue
            lo,hi=BOUNDS[c]
            if not lo <= v <= hi: errors.append(f"out-of-range {c} at CSV line {i}")
        try:
            if float(r["temp_min_c"]) > float(r["temp_max_c"]):
                errors.append(f"temp_min_c exceeds temp_max_c at CSV line {i}")
            if float(r["humidity_avg_pct"]) > float(r["humidity_max_pct"]):
                errors.append(f"humidity average exceeds max at CSV line {i}")
            if float(r["rain_max_hourly_mm"]) > float(r["rain_total_mm"])+1e-6:
                errors.append(f"hourly rain maximum exceeds daily total at CSV line {i}")
        except (ValueError,TypeError): pass
        if r["climate_zone"] != "unclassified":
            errors.append(f"unexpected unverified climate zone at CSV line {i}")
        if any(r[k] != "" for k in LABELS):
            errors.append(f"non-empty ground-truth label at CSV line {i}")
    return {"rows":len(rows),"unique_location_days":len(seen),"errors":errors,
            "missing_weather_features":sum(1 for e in errors if e.startswith("missing "))}

if __name__=="__main__":
    result=check()
    print(result)
    raise SystemExit(1 if result["errors"] else 0)
