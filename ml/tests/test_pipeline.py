import contextlib
import io
import json
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from climora_data import api, features
from climora_data.collect import LOCATION_COLUMNS, collect
from climora_data.combine_labels import combine
from climora_data.common import (FEATURES, LABELS, SHEET_COLUMNS, read_csv, write_csv)
from climora_data.merge_labels import merge
from climora_data.pilot import make_sheet, select
from climora_data.probe import probe, summarise

FIXTURE = Path(__file__).parent / "fixtures/hours.json"
DAY = date(2000, 1, 1)


def payload():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


class Features(unittest.TestCase):
    def day(self, data):
        return features.daily_features(features.hourly_table(data), DAY)

    def test_preceding_hour_window(self):
        row = self.day(payload())
        # 00:00 on the day belongs to the day before; next day's 00:00 belongs to this day.
        self.assertEqual((row["rain_total_mm"], row["rain_max_hourly_mm"], row["uv_max"]), (3, 3, 8))

    def test_missing_hour_blanks_only_affected_values(self):
        data = payload()
        data["hourly"]["temperature_2m"][5] = None
        data["hourly"]["uv_index"][2] = None  # night hour
        row = self.day(data)
        self.assertEqual((row["temp_min_c"], row["temp_max_c"]), ("", ""))
        self.assertEqual((row["feels_like_max_c"], row["uv_max"]), (22, 8))

    def test_missing_daylight_uv_is_blank(self):
        data = payload()
        data["hourly"]["uv_index"][10] = None
        self.assertEqual(self.day(data)["uv_max"], "")

    def test_implausible_value_and_wrong_timezone(self):
        data = payload()
        data["hourly"]["relative_humidity_2m"][3] = 140
        self.assertEqual(self.day(data)["humidity_max_pct"], "")
        data["utc_offset_seconds"] = 0
        with self.assertRaises(ValueError):
            features.hourly_table(data)

    def test_probe_counts_values_not_fields(self):
        empty = {f"2000-01-01T{h:02}:00": None for h in range(24)}
        self.assertIsNone(summarise(empty)["first_value"])
        self.assertEqual(summarise(empty)["hours_with_value_pct"], 0)


class Api(unittest.TestCase):
    def test_raw_is_unchanged_with_url_and_time(self):
        body = b'{"hourly": {}}\n'
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            api.fetch("https://x", tmp, tmp / "u.json", 1, get=lambda url: (200, body))
            meta = json.loads(next(tmp.glob("*.meta.json")).read_text())
            self.assertEqual((tmp / meta["body_file"]).read_bytes(), body)
            self.assertEqual(meta["url"], "https://x")
            self.assertTrue(meta["retrieved_at"])

    def test_dropped_connection_is_retried(self):
        response = mock.MagicMock()
        response.__enter__.return_value.status = 200
        response.__enter__.return_value.read.return_value = b"{}"
        with mock.patch("urllib.request.urlopen", side_effect=[ConnectionResetError(), response]):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(api.http_get("https://x", sleep=lambda s: None), (200, b"{}"))

    def test_day_budget_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(api.ApiError):
                api.throttle(Path(tmp) / "u.json", 9001)


class Labelling(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        (self.root / "config.json").write_text(json.dumps({
            "source": "historical_forecast", "source_approved_by": "test", "model": "best_match",
            "start_date": "2000-01-01", "end_date": "2000-01-01",
            "pilot_rows": 100, "pilot_seed": 1}))
        self.locations = self.root / "data/external/locations.csv"

    def quiet(self, function, *args, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()):
            return function(*args, **kwargs)

    def answers(self, name, labeller, value="1"):
        rows = read_csv(self.root / "data/interim/labelling_sheet.csv")
        for row in rows:
            row.update({label: value for label in LABELS})
            row.update(labeller_id=labeller, guideline_version="t")
        path = self.root / name
        write_csv(path, SHEET_COLUMNS, rows)
        return path

    def build(self):
        write_csv(self.locations, LOCATION_COLUMNS, [dict(zip(
            LOCATION_COLUMNS, ["t1", "test", "9", "7", "zone", "test"]))])
        body = FIXTURE.read_bytes()
        self.quiet(collect, self.root, get=lambda url: (200, body))
        self.quiet(make_sheet, self.root)
        self.quiet(combine, self.answers("a.csv", "A"), self.answers("b.csv", "B"), self.root)

    def edit_final(self, **changes):
        path = self.root / "data/interim/labels_final.csv"
        rows = read_csv(path)
        rows[0].update(changes)
        write_csv(path, list(rows[0]), rows)
        return path, rows

    def test_saved_report_makes_no_requests(self):
        write_csv(self.locations, LOCATION_COLUMNS, [dict(zip(
            LOCATION_COLUMNS, ["t1", "test", "9", "7", "zone", "test"]))])

        def get(url):
            names = url.split("hourly=")[1].split("&")[0].split(",")
            times = payload()["hourly"]["time"]
            hourly = {"time": times, **{n: [1] * len(times) for n in names}}
            return 200, json.dumps({"hourly": hourly}).encode()

        self.quiet(probe, self.root, get=get, start=DAY, end=DAY)
        again = self.quiet(probe, self.root, get=lambda url: self.fail("no requests"),
                           start=DAY, end=DAY, saved=True)
        self.assertEqual(set(again), {"historical_forecast", "previous_runs"})

    def test_collection_off_without_locations(self):
        with self.assertRaises(SystemExit):
            collect(self.root, get=lambda url: self.fail("must not call the API"))
        self.assertEqual(read_csv(self.locations), [])
        self.assertFalse((self.root / "data/raw").exists())

    def test_sheet_is_empty_and_only_reviewed_rows_merge(self):
        self.build()
        sheet = read_csv(self.root / "data/interim/labelling_sheet.csv")
        self.assertTrue(all(sheet[0][c] == "" for c in LABELS + ["review_status"]))
        self.assertEqual(self.quiet(merge, self.root)["rows"], 0)
        self.edit_final(labeller_id="C", review_status="reviewed")
        self.assertEqual(self.quiet(merge, self.root)["rows"], 1)

    def test_merge_rejects_bad_values_and_duplicates(self):
        self.build()
        for bad in ("", "2", "yes", "1.0"):
            self.edit_final(labeller_id="C", review_status="reviewed", hydrate=bad)
            with self.assertRaises(SystemExit):
                merge(self.root)
        path, rows = self.edit_final(hydrate="1")
        write_csv(path, list(rows[0]), rows * 2)
        with self.assertRaises(SystemExit):
            merge(self.root)

    def test_disagreement_is_left_blank(self):
        self.build()
        (self.root / "data/interim/labels_raw.csv").unlink()
        (self.root / "data/interim/labels_final.csv").unlink()
        self.quiet(combine, self.answers("a.csv", "A", "1"), self.answers("b.csv", "B", "0"), self.root)
        self.assertEqual(read_csv(self.root / "data/interim/labels_final.csv")[0]["hydrate"], "")

    def test_pilot_spreads_months_and_locations(self):
        rows = [{"row_id": f"{p}{m}{i}", "location_id": p, "month": m}
                for p in "ab" for m in range(1, 13) for i in range(20)]
        chosen = select(rows, 48, 1)
        self.assertEqual({sum(r["month"] == m for r in chosen) for m in range(1, 13)}, {4})
        self.assertEqual(sum(r["location_id"] == "a" for r in chosen), 24)


if __name__ == "__main__":
    unittest.main()
