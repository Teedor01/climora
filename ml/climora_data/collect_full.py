"""Fetch Historical Forecast responses for registry and candidate locations. Resumable.

Saved HTTP 200 responses are reused, so re-running only requests what is missing.
One failed request is recorded and does not stop the rest. Needs network access.
Check Open-Meteo's terms first: the free API is for non-commercial use.

    python -m climora_data.collect_full --dry-run
    python -m climora_data.collect_full
"""
import argparse
import json
from datetime import date, timedelta
from urllib.parse import parse_qs, urlsplit

from . import api, features
from .collect import chunks, lagos_today
from .common import ML
from .full import FIRST_DAY, locations


def covered(folder):
    """Days already held in successful responses."""
    days = set()
    for path in folder.glob("*.meta.json"):
        meta = json.loads(path.read_text(encoding="utf-8"))
        if meta.get("http_status") != 200:
            continue
        query = parse_qs(urlsplit(meta["url"]).query)
        day, last = (date.fromisoformat(query[k][0]) for k in ("start_date", "end_date"))
        while day <= last:
            days.add(day)
            day += timedelta(days=1)
    return days


def plan(root=ML, end=None):
    end = end or lagos_today() - timedelta(days=2)
    for loc, place in sorted(locations(root).items()):
        folder = root / "data/raw/historical_forecast-evidence" / loc
        have = covered(folder)
        for first, last in chunks(FIRST_DAY, end):
            after = last + timedelta(days=1)  # needed for preceding-hour values
            missing = [first + timedelta(days=i) for i in range((after - first).days + 1)]
            missing = [d for d in missing if d not in have]
            if not missing:
                continue
            start = max(first, missing[0] - timedelta(days=1))
            url = api.build_url("historical_forecast", place["latitude"], place["longitude"],
                                start, after, features.VARIABLES)
            yield loc, folder, url, api.call_weight((after - start).days + 1, len(features.VARIABLES))


def collect(root=ML, end=None, get=api.http_get):
    done, failed = 0, []
    for loc, folder, url, weight in plan(root, end):
        try:
            api.fetch(url, folder, root / "data/state/usage.json", weight, get=get)
            done += 1
        except (api.ApiError, ValueError) as error:
            failed.append({"location_id": loc, "url": url, "error": str(error)})
            if "budget reached" in str(error):
                break
    log = root / "data/interim/collection_failures.json"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(json.dumps(failed, indent=2), encoding="utf-8")
    print(f"{done} requests available, {len(failed)} failed (see {log.name})")
    return done, failed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--end", type=date.fromisoformat)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.dry_run:
        requests = list(plan(end=args.end))
        print(f"{len(requests)} requests, about {sum(r[3] for r in requests):.0f} weighted calls, "
              f"{len({r[0] for r in requests})} locations")
    else:
        collect(end=args.end)
