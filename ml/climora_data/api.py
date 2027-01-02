"""Open-Meteo requests: rate limiting and unchanged raw storage."""
import hashlib
import http.client
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ENDPOINTS = {
    "historical_forecast": "https://historical-forecast-api.open-meteo.com/v1/forecast",
    "historical_weather": "https://archive-api.open-meteo.com/v1/archive",
    "previous_runs": "https://previous-runs-api.open-meteo.com/v1/forecast",
    "forecast": "https://api.open-meteo.com/v1/forecast",
}
# (window in seconds, ceiling): 90% of the free-tier limits.
LIMITS = [(60, 540), (3600, 4500), (86400, 9000), (30 * 86400, 270000)]


class ApiError(RuntimeError):
    pass


def build_url(source, lat, lon, start, end, variables, model="best_match"):
    query = {
        "latitude": lat, "longitude": lon,
        "start_date": start.isoformat(), "end_date": end.isoformat(),
        "hourly": ",".join(variables), "timezone": "Africa/Lagos",
    }
    if model != "best_match":
        query["models"] = model
    return ENDPOINTS[source] + "?" + urllib.parse.urlencode(query, safe=",/")


def call_weight(days, variables):
    """Conservative estimate: long ranges and many variables count as several calls."""
    return max(1.0, days / 14) * max(1.0, variables / 10)


def throttle(ledger, weight, clock=time.time, sleep=time.sleep):
    ledger = Path(ledger)
    used = json.loads(ledger.read_text()) if ledger.exists() else []
    while True:
        now = clock()
        used = [u for u in used if now - u[0] < LIMITS[-1][0]]
        wait = 0
        for window, ceiling in LIMITS:
            inside = [u for u in used if now - u[0] < window]
            if sum(u[1] for u in inside) + weight > ceiling:
                if window > 3600 or not inside:
                    raise ApiError("Daily or monthly call budget reached. Run again later.")
                wait = max(wait, window - (now - inside[0][0]) + 1)
        if not wait:
            break
        sleep(wait)
    used.append([clock(), weight])
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text(json.dumps(used))


def http_get(url, sleep=time.sleep, waits=(2, 5, 15, 30, 60)):
    """GET with retries, because connections are sometimes dropped mid-run."""
    request = urllib.request.Request(url, headers={"User-Agent": "climora-ml (non-commercial)"})
    for wait in (*waits, None):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()
        except (OSError, http.client.HTTPException) as error:
            if wait is None:
                raise ApiError(f"Could not reach Open-Meteo after retries: {error}") from error
            print(f"  connection problem, retrying in {wait}s", flush=True)
            sleep(wait)


def fetch(url, folder, ledger, weight, get=http_get, refresh=False):
    """Return parsed JSON. The body is saved byte for byte, with a .meta.json beside it."""
    folder = Path(folder)
    key = hashlib.sha256(url.encode()).hexdigest()[:16]
    if not refresh:
        for meta_path in sorted(folder.glob(f"{key}_*.meta.json"), reverse=True):
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            body = (folder / meta["body_file"]).read_bytes()
            if meta["url"] == url and meta["http_status"] == 200 \
                    and hashlib.sha256(body).hexdigest() == meta["sha256"]:
                return json.loads(body)
    throttle(ledger, weight)
    status, body = get(url)
    retrieved = datetime.now(timezone.utc)
    stem = f"{key}_{retrieved:%Y%m%dT%H%M%S%fZ}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{stem}.json").write_bytes(body)
    (folder / f"{stem}.meta.json").write_text(json.dumps({
        "url": url, "retrieved_at": retrieved.isoformat(), "http_status": status,
        "sha256": hashlib.sha256(body).hexdigest(), "body_file": f"{stem}.json",
        "credit": "Weather data by Open-Meteo.com (CC BY 4.0)",
    }, indent=2), encoding="utf-8")
    if status != 200:
        raise ApiError(f"HTTP {status}: {body[:300].decode(errors='replace')}")
    return json.loads(body)
