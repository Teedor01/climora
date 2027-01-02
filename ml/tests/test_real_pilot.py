import csv
import unittest
from pathlib import Path

from climora_data.build_from_probe import EXPECTED_HEADER, LABELS, ROOT
from climora_data.quality import check


class RealPilotDataset(unittest.TestCase):
    def test_dataset_schema_and_quality(self):
        path = ROOT / "data/interim/pilot_v0.2.0_dataset.csv"
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            self.assertEqual(reader.fieldnames, EXPECTED_HEADER)
            rows = list(reader)
        self.assertEqual(len(rows), 100)
        self.assertEqual(check(path)["errors"], [])
        self.assertTrue(all(r["data_kind"] == "modelled" for r in rows))
        self.assertTrue(all(all(r[k] == "" for k in LABELS) for r in rows))

    def test_each_row_has_traceable_source(self):
        path = ROOT / "data/interim/row_provenance.csv"
        with path.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 100)
        self.assertTrue(all(r["source_url"].startswith(
            "https://historical-forecast-api.open-meteo.com/") for r in rows))
        self.assertTrue(all(r["http_status"] == "200" for r in rows))
        self.assertTrue(all(r["response_sha256"] for r in rows))
        self.assertTrue(all(not r["forecast_issue_time"] and not r["forecast_lead_time"] for r in rows))

    def test_location_registry_excludes_unverified_baizare(self):
        path = ROOT / "data/external/locations.csv"
        with path.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 6)
        self.assertNotIn("baizare-kaduna", {r["location_id"] for r in rows})
        for row in rows:
            self.assertTrue(4 <= float(row["latitude"]) <= 14)
            self.assertTrue(2.5 <= float(row["longitude"]) <= 15)
            self.assertIn(row["climate_zone"], {"Am", "Aw"})

    def test_two_annotation_sheets_and_empty_raw_labels_exist(self):
        base = ROOT / "data/interim"
        for name in ("annotator_1_sheet.csv", "annotator_2_sheet.csv"):
            with (base / "annotation_sheets" / name).open(newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                self.assertEqual(reader.fieldnames, EXPECTED_HEADER)
                rows = list(reader)
                self.assertEqual(len(rows), 100)
        with (base / "labels_raw.csv").open(newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            self.assertEqual(next(reader), ["row_id", *LABELS, "labeller_id", "guideline_version", "comment"])
            self.assertEqual(list(reader), [])


if __name__ == "__main__":
    unittest.main()
