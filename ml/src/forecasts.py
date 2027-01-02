"""Build daily features from the forecasts saved by climora_data.save_forecast.

lead_days is the target date minus the date the forecast was saved (0 means same day).
Only dataset days that a saved forecast covers can be matched.
"""
import json
import sys
from datetime import date, datetime, timedelta

from climora_data import features
from climora_data.common import FEATURES, ML, read_csv, write_csv

from .schema import load_model_config

COLUMNS = ["row_id", "date", "location_id", "lead_days", "issued_at", *FEATURES,
           "data_source", "data_kind"]


def build(root=ML):
    leads = set(load_model_config(root)["forecast_lead_days"])
    wanted = {}
    for row in read_csv(root / "data/processed/dataset.csv"):
        wanted.setdefault(row["location_id"], []).append(row)
    out, seen, incomplete = [], set(), 0
    for location, rows in wanted.items():
        folder = root / "data/raw/forecast" / location
        metas = [json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("*.meta.json")]
        for meta in sorted(metas, key=lambda m: m["retrieved_at"]):
            if meta["http_status"] != 200:
                continue
            issued = (datetime.fromisoformat(meta["retrieved_at"]) + timedelta(hours=1)).date()
            table = features.hourly_table(json.loads((folder / meta["body_file"]).read_bytes()))
            for row in rows:
                lead = (date.fromisoformat(row["date"]) - issued).days
                if lead not in leads or (row["row_id"], lead) in seen:
                    continue
                seen.add((row["row_id"], lead))
                values = features.daily_features(table, date.fromisoformat(row["date"]))
                values["climate_zone"] = row["climate_zone"]
                incomplete += any(values[f] == "" for f in FEATURES)
                out.append({"row_id": row["row_id"], "date": row["date"], "location_id": location,
                            "lead_days": lead, "issued_at": meta["retrieved_at"], **values,
                            "data_source": "open-meteo:forecast", "data_kind": "forecast"})
    if not out:
        raise ValueError("No saved forecast covers any dataset day. Nothing written.")
    write_csv(root / "data/processed/forecast_features.csv", COLUMNS, out)
    print(f"{len(out)} forecast rows; {incomplete} have at least one blank feature.")
    return out


if __name__ == "__main__":
    try:
        build()
    except (ValueError, OSError, KeyError) as error:
        sys.exit(f"Stopped: {error}")
