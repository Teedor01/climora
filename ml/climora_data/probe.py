"""Test which variables have actual values, from which date. Adds nothing to the dataset."""
import json
from datetime import date, timedelta

from . import api, features
from .collect import chunks, lagos_today
from .common import ML, load_config, read_csv

EVIDENCE = "../docs/05-quality/evidence/open-meteo"
PREVIOUS = [v for v in features.VARIABLES if v != "is_day"]


def probe_points(root):
    path = root / "data/external/locations.csv"
    rows = read_csv(path) if path.exists() else []
    if rows:
        return [(r["location_id"], r["latitude"], r["longitude"]) for r in rows]
    points = []
    for file in sorted((root / EVIDENCE).glob("*.json")):
        data = json.loads(file.read_text(encoding="utf-8-sig"))
        points.append((file.stem, data["latitude"], data["longitude"]))
    if not points:
        folder = (root / EVIDENCE).resolve()
        raise SystemExit(f"No probe points: locations.csv is empty and there are no .json files in {folder}")
    return points


def summarise(values):
    """values: {timestamp: value}."""
    days = {}
    for stamp, value in values.items():
        days.setdefault(stamp[:10], []).append(value)
    present = sorted(t for t, v in values.items() if v is not None)
    full = sorted(d for d, v in days.items() if len(v) == 24 and None not in v)
    first = present[0] if present else None
    since = [v for t, v in values.items() if first and t >= first]
    return {
        "first_value": first, "first_complete_day": full[0] if full else None,
        "hours_with_value_pct": round(100 * len(present) / len(values), 1) if values else 0,
        "blank_since_first_pct": round(100 * since.count(None) / len(since), 1) if since else None,
    }


def scan(root, get, source, point, variables, start, end, model):
    name, lat, lon = point
    merged = {v: {} for v in variables}
    errors = {}
    for first, last in chunks(start, end):
        for group in ([variables] if source != "previous_runs" else [[v] for v in variables]):
            url = api.build_url(source, lat, lon, first, last, group, model)
            try:
                payload = api.fetch(url, root / "data/probe/raw" / source / name,
                                    root / "data/state/usage.json",
                                    api.call_weight((last - first).days + 1, len(group)), get=get)
            except api.ApiError as error:
                if not str(error).startswith("HTTP 400"):
                    raise
                for v in group:
                    errors[v] = str(error)
                    merged[v].update({f"{first}T00:00": None})
                continue
            hourly = payload["hourly"]
            for v in group:
                column = hourly.get(v) or [None] * len(hourly["time"])
                merged[v].update(zip(hourly["time"], column))
    return merged, errors


def probe(root=ML, get=api.http_get, start=date(2021, 1, 1), end=None):
    config = load_config(root)
    end = end or lagos_today() - timedelta(days=2)
    result = {}
    for point in probe_points(root):
        for source, variables in (
            (config["source"], features.VARIABLES),
            ("previous_runs", [f"{v}_previous_day1" for v in PREVIOUS]),
        ):
            values, errors = scan(root, get, source, point, variables, start, end, config["model"])
            for variable in variables:
                entry = summarise(values[variable])
                entry["error"] = errors.get(variable)
                result.setdefault(source, {}).setdefault(variable, {})[point[0]] = entry
            print(f"checked {point[0]} on {source}", flush=True)

    lines = [f"# Open-Meteo probe, {start} to {end}", "",
             "Probe only. Weather data by Open-Meteo.com (CC BY 4.0).", ""]
    for source, variables in result.items():
        lines += [f"## {source}", "",
                  "| Variable | Locations with values | Earliest value | Earliest complete day (all locations with values) | Worst blank % since first value |",
                  "|---|---|---|---|---|"]
        for variable, places in variables.items():
            have = [p for p in places.values() if p["first_value"]]
            days = [p["first_complete_day"] for p in have]
            lines.append("| {} | {}/{} | {} | {} | {} |".format(
                variable, len(have), len(places),
                min((p["first_value"] for p in have), default="none"),
                max(days) if days and all(days) else "none",
                max((p["blank_since_first_pct"] for p in have), default="n/a")))
        for variable, places in variables.items():
            messages = {p["error"] for p in places.values() if p["error"]}
            lines += [f"- {variable} request error: {m[:200]}" for m in sorted(messages)[:2]]
        lines.append("")
    rain = result[config["source"]]["precipitation_probability"]
    if any(p["first_value"] is None or p["blank_since_first_pct"] > 50 for p in rain.values()):
        lines.append("**Rain probability is missing or mostly blank for at least one location. "
                     "It has not been dropped; raise this with the team.**")
    folder = root / "data/probe"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (folder / "report.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print("\n".join(lines))
    return result


if __name__ == "__main__":
    try:
        probe()
    except api.ApiError as error:
        raise SystemExit(f"Stopped: {error}")
