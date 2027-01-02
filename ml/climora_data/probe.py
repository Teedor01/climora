"""Test which variables have actual values, from which date. Adds nothing to the dataset."""
import json
import sys
import urllib.parse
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
    def request(group, first, last):
        url = api.build_url(source, lat, lon, first, last, group, model)
        payload = api.fetch(url, root / "data/probe/raw" / source / name,
                            root / "data/state/usage.json",
                            api.call_weight((last - first).days + 1, len(group)), get=get)
        hourly = payload["hourly"]
        for v in group:
            merged[v].update(zip(hourly["time"], hourly.get(v) or [None] * len(hourly["time"])))

    for first, last in chunks(start, end):
        try:
            request(variables, first, last)
        except api.ApiError as error:
            if not str(error).startswith("HTTP 400"):
                raise
            # One unsupported variable rejects the whole request, so ask one at a time.
            for v in variables:
                try:
                    request([v], first, last)
                except api.ApiError as single:
                    if not str(single).startswith("HTTP 400"):
                        raise
                    errors[v] = str(single)
                    merged[v][f"{first}T00:00"] = None
    return merged, errors


def read_saved(root, source, name):
    """Saved responses only: {variable: {time: value}}, errors, {variable: chunk starts}."""
    values, errors, seen = {}, {}, {}
    folder = root / "data/probe/raw" / source / name
    for meta_path in sorted(folder.glob("*.meta.json")):
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        query = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(meta["url"]).query))
        group = query["hourly"].split(",")
        if meta["http_status"] == 200:
            hourly = json.loads((folder / meta["body_file"]).read_bytes())["hourly"]
        elif meta["http_status"] == 400 and len(group) == 1:
            errors[group[0]] = f"HTTP 400 for {group[0]}"
            hourly = {"time": [f"{query['start_date']}T00:00"]}
        else:
            continue
        for v in group:
            column = hourly.get(v) or [None] * len(hourly["time"])
            values.setdefault(v, {}).update(zip(hourly["time"], column))
            seen.setdefault(v, set()).add(query["start_date"])
    return values, errors, seen


def probe(root=ML, get=api.http_get, start=date(2021, 1, 1), end=None, saved=False):
    config = load_config(root)
    end = end or lagos_today() - timedelta(days=2)
    result, incomplete, chunks_seen = {}, [], {}
    for point in probe_points(root):
        for source, variables in (
            (config["source"], features.VARIABLES),
            ("previous_runs", [f"{v}_previous_day1" for v in PREVIOUS]),
        ):
            if saved:
                values, errors, seen = read_saved(root, source, point[0])
                wanted = len(chunks_seen.setdefault(point[0], list(chunks(start, end))))
                if any(len(seen.get(v, ())) < wanted for v in variables):
                    incomplete.append(f"{point[0]} on {source}")
                    continue
            else:
                values, errors = scan(root, get, source, point, variables, start, end, config["model"])
            for variable in variables:
                entry = summarise(values[variable])
                entry["error"] = errors.get(variable)
                result.setdefault(source, {}).setdefault(variable, {})[point[0]] = entry
            print(f"checked {point[0]} on {source}", flush=True)

    lines = [f"# Open-Meteo probe, {start} to {end}", "",
             "Probe only. Weather data by Open-Meteo.com (CC BY 4.0).", ""]
    if incomplete:
        lines += ["Not fully saved, so left out: " + ", ".join(incomplete) + ".", ""]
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
    rain = result.get(config["source"], {}).get("precipitation_probability", {})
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
        probe(saved="--saved" in sys.argv[1:])
    except api.ApiError as error:
        raise SystemExit(f"Stopped: {error}")
