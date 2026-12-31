"""Feature encoding shared by training, evaluation, export and inference."""
import json
import math

import numpy as np

from climora_data.common import FEATURES, LABELS, ML

NUMERIC = [f for f in FEATURES if f not in ("climate_zone", "month")]
RANGES = {
    "temp_min_c": (-60, 60), "temp_max_c": (-60, 60), "feels_like_max_c": (-60, 80),
    "humidity_avg_pct": (0, 100), "humidity_max_pct": (0, 100), "uv_max": (0, 20),
    "rain_total_mm": (0, 7200), "rain_max_hourly_mm": (0, 300), "rain_prob_max_pct": (0, 100),
    "wind_max_kmh": (0, 300), "gust_max_kmh": (0, 300), "month": (1, 12),
}


class InvalidInput(ValueError):
    pass


def load_model_config(root=ML):
    return json.loads((root / "model_config.json").read_text(encoding="utf-8-sig"))


def validate(row, zones):
    """Return clean feature values. Nothing is filled in or clipped."""
    clean = {}
    for name in FEATURES:
        value = row.get(name)
        if value is None or value == "":
            raise InvalidInput(f"missing {name}")
        if name == "climate_zone":
            if value not in zones:
                raise InvalidInput(f"unknown climate_zone {value!r}")
            clean[name] = value
            continue
        if isinstance(value, bool):
            raise InvalidInput(f"{name} is not a number")
        try:
            number = float(value)
        except (TypeError, ValueError):
            raise InvalidInput(f"{name} is not a number") from None
        low, high = RANGES[name]
        if not math.isfinite(number) or not low <= number <= high:
            raise InvalidInput(f"{name} out of range: {value}")
        if name == "month" and number != int(number):
            raise InvalidInput("month must be a whole number")
        clean[name] = number
    if clean["temp_min_c"] > clean["temp_max_c"]:
        raise InvalidInput("temp_min_c is above temp_max_c")
    return clean


def column_names(zones):
    return [*NUMERIC, "month_sin", "month_cos", *[f"zone={z}" for z in zones]]


def encode(rows, zones):
    """rows must already be validated. Month is cyclic, climate zone is one-hot."""
    out = []
    for row in rows:
        angle = 2 * math.pi * (row["month"] - 1) / 12
        out.append([*[row[n] for n in NUMERIC], math.sin(angle), math.cos(angle),
                    *[float(row["climate_zone"] == z) for z in zones]])
    return np.array(out, dtype=np.float32)


def targets(rows):
    return np.array([[int(r[label]) for label in LABELS] for r in rows])
