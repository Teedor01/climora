"""Hourly response to one row of daily features. Nothing is ever filled in."""
from datetime import date, datetime, timedelta

VARIABLES = [
    "temperature_2m", "apparent_temperature", "relative_humidity_2m", "uv_index",
    "is_day", "precipitation", "precipitation_probability",
    "wind_speed_10m", "wind_gusts_10m",
]
UNITS = {
    "temperature_2m": "°C", "apparent_temperature": "°C", "relative_humidity_2m": "%",
    "precipitation": "mm", "precipitation_probability": "%",
    "wind_speed_10m": "km/h", "wind_gusts_10m": "km/h",
}
# Plausibility bounds from docs/02-architecture/data-architecture.md (assumptions).
BOUNDS = {
    "temperature_2m": (-60, 60), "apparent_temperature": (-60, 80),
    "relative_humidity_2m": (0, 100), "uv_index": (0, 20), "precipitation": (0, 300),
    "precipitation_probability": (0, 100), "wind_speed_10m": (0, 300),
    "wind_gusts_10m": (0, 300),
}


def hourly_table(payload, rejected=None):
    """{variable: {timestamp: value}}. Implausible values become missing."""
    if payload.get("utc_offset_seconds") != 3600:
        raise ValueError("Response is not in Africa/Lagos time (UTC+1).")
    units = payload.get("hourly_units", {})
    for name, unit in UNITS.items():
        # A variable with no data at all may come back with the unit "undefined".
        if units.get(name) not in (None, "undefined", unit):
            raise ValueError(f"{name}: expected {unit}, got {units[name]}")
    hourly = payload["hourly"]
    table = {}
    for name in VARIABLES:
        values = hourly.get(name) or [None] * len(hourly["time"])
        low, high = BOUNDS.get(name, (0, 1))
        column = {}
        for stamp, value in zip(hourly["time"], values):
            if value is not None and not low <= value <= high:
                if rejected is not None:
                    rejected.append({"variable": name, "time": stamp, "value": value})
                value = None
            column[stamp] = value
        table[name] = column
    return table


def stamps(day, first):
    start = datetime.combine(day, datetime.min.time())
    return [(start + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M") for h in range(first, first + 24)]


def complete(column, times, function, digits=2):
    values = [column.get(t) for t in times]
    if not values or any(v is None for v in values):
        return ""
    return round(function(values), digits)


def daily_features(table, day):
    # Instant values are stamped 00:00..23:00. Preceding-hour values (rain,
    # probability, gusts, UV) covering this day are stamped 01:00..next 00:00.
    instant, preceding = stamps(day, 0), stamps(day, 1)
    flags = table["is_day"]
    if any(flags.get(t) is None for t in stamps(day, 0) + preceding[-1:]):
        uv = ""
    else:
        # An hour counts as daylight if the sun is up at either end of it.
        daylight = [t for before, t in zip(instant, preceding) if flags[before] or flags[t]]
        uv = complete(table["uv_index"], daylight, max)
    mean = lambda values: sum(values) / len(values)
    return {
        "temp_min_c": complete(table["temperature_2m"], instant, min),
        "temp_max_c": complete(table["temperature_2m"], instant, max),
        "feels_like_max_c": complete(table["apparent_temperature"], instant, max),
        "humidity_avg_pct": complete(table["relative_humidity_2m"], instant, mean, 1),
        "humidity_max_pct": complete(table["relative_humidity_2m"], instant, max),
        "uv_max": uv,
        "rain_total_mm": complete(table["precipitation"], preceding, sum),
        "rain_max_hourly_mm": complete(table["precipitation"], preceding, max),
        "rain_prob_max_pct": complete(table["precipitation_probability"], preceding, max),
        "wind_max_kmh": complete(table["wind_speed_10m"], instant, max),
        "gust_max_kmh": complete(table["wind_gusts_10m"], preceding, max),
        "month": day.month,
    }
