"""Save today's live forecast for every location. Run once a day; a missed day is lost.

The daily forecast is the only source here with UV and rain probability as they were
predicted. Responses are stored unchanged under data/raw/forecast/.
"""
import sys
from datetime import timedelta

from . import api, features
from .collect import lagos_today
from .common import ML, load_config
from .probe import probe_points

# Today plus 7 days ahead, plus one more because rain, gusts and UV need the next 00:00.
DAYS = 9


def save(root=ML, get=api.http_get, today=None):
    today = today or lagos_today()
    model = load_config(root)["model"]
    failed = []
    points = probe_points(root)
    for name, lat, lon in points:
        url = api.build_url("forecast", lat, lon, today, today + timedelta(days=DAYS - 1),
                            features.VARIABLES, model)
        try:
            # The URL carries today's date, so a second run on the same day reuses the file.
            api.fetch(url, root / "data/raw/forecast" / name, root / "data/state/usage.json",
                      api.call_weight(DAYS, len(features.VARIABLES)), get=get)
        except api.ApiError as error:
            failed.append(f"{name}: {error}")
    print(f"{today}: saved {len(points) - len(failed)} of {len(points)} locations.")
    if failed:
        raise api.ApiError("; ".join(failed))


if __name__ == "__main__":
    try:
        save()
    except (api.ApiError, ValueError) as error:
        sys.exit(f"Stopped: {error}")
