"""Tests for the full example set and annotation workflow.

Labels created here are software fixtures in a temporary directory. They are
never written into the project's data.
"""
import json
import shutil
import tempfile
import unittest
from datetime import date
from pathlib import Path

from climora_data import annotation as ann
from climora_data import api, collect_full, features, full, report
from climora_data.build_from_probe import EXPECTED_HEADER
from climora_data.common import LABELS, ML, read_csv, write_csv


class RealExamples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = read_csv(ML / "data/interim/weather_examples.csv")
        cls.prov = read_csv(ML / "data/interim/weather_provenance.csv")

    def test_size_schema_and_blank_labels(self):
        self.assertGreaterEqual(len(self.rows), 5000)
        self.assertEqual(list(self.rows[0]), EXPECTED_HEADER)
        self.assertTrue(all(r[c] == "" for r in self.rows for c in LABELS))

    def test_quality_checks_have_no_failures(self):
        failures = report.checks(self.rows, self.prov, ML)
        self.assertEqual({k: v for k, v in failures.items() if v}, {})

    def test_values_match_the_preserved_responses(self):
        by_id = {r["row_id"]: r for r in self.rows}
        for p in self.prov[::97]:
            table = features.hourly_table(json.loads((ML / p["response_file"]).read_bytes()))
            values = features.daily_features(table, date.fromisoformat(p["date"]))
            for name in full.NUMERIC:
                self.assertEqual(float(by_id[p["row_id"]][name]), float(values[name]))

    def test_batches_cover_every_row_once_without_labels(self):
        manifest = read_csv(ML / "data/interim/annotation/batch_manifest.csv")
        self.assertEqual(sorted(m["row_id"] for m in manifest), sorted(r["row_id"] for r in self.rows))

    def test_final_dataset_is_empty_until_people_annotate(self):
        if not read_csv(ML / "data/interim/annotation/labels_raw.csv"):
            self.assertEqual(read_csv(ML / "data/processed/dataset.csv"), [])


class Workflow(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.examples = read_csv(ML / "data/interim/weather_examples.csv")[:6]
        write_csv(self.root / "data/interim/weather_examples.csv", EXPECTED_HEADER, self.examples)
        ann.make_batches(self.root)
        write_csv(ann.paths(self.root)["annotators"], ["annotator_id", "name", "role"], [
            {"annotator_id": i, "name": "test fixture", "role": role} for i, role in
            [("T1", "annotator"), ("T2", "annotator"), ("T3", "third_reviewer")]])

    def sheet(self, who, flip=(), version="test-v1", edit=None):
        rows = [dict(r, **{c: "1" for c in LABELS}, labeller_id=who, guideline_version=version)
                for r in self.examples]
        for row in rows:
            if row["row_id"] in flip:
                row["hydrate"] = "0"
        if edit:
            rows[0].update(edit)
        path = self.root / f"{who}_{version}.csv"
        write_csv(path, EXPECTED_HEADER, rows)
        return path

    def approve(self, version="test-v1"):
        (self.root / "annotation_approval.json").write_text(json.dumps({
            "approved_guideline_version": version, "approved_by": "fixture",
            "approved_on": "2027-01-01"}))

    def both(self, flip=()):
        ann.import_sheet(self.sheet("T1"), self.root)
        ann.import_sheet(self.sheet("T2", flip), self.root)

    def test_nothing_is_final_without_approval(self):
        self.both()
        self.assertEqual(ann.finalize(self.root)["rows"], 0)
        self.approve()
        self.assertEqual(ann.finalize(self.root)["rows"], 6)

    def test_disagreement_needs_independent_third_reviewer(self):
        disputed = self.examples[0]["row_id"]
        self.both(flip={disputed})
        self.approve()
        self.assertEqual(ann.finalize(self.root)["rows"], 5)
        queue = read_csv(ann.paths(self.root)["queue"])
        decision = dict(queue[0], method="third_reviewer", reviewer_id="T1", decision="0",
                        rationale="fixture", decided_on="2027-01-02")
        filled = self.root / "decision.csv"
        write_csv(filled, ann.ADJUDICATION, [decision])
        with self.assertRaises(ann.Rejected):
            ann.adjudicate(filled, self.root)
        write_csv(filled, ann.ADJUDICATION, [dict(decision, reviewer_id="T3")])
        ann.adjudicate(filled, self.root)
        self.assertEqual(ann.finalize(self.root)["rows"], 6)
        final = {r["row_id"]: r for r in read_csv(ann.paths(self.root)["dataset"])}
        self.assertEqual(final[disputed]["hydrate"], "0")
        self.assertEqual(final[disputed]["labeller_id"], "T1;T2;T3")
        raw = read_csv(ann.paths(self.root)["labels_raw"])
        self.assertEqual(sorted(r["hydrate"] for r in raw if r["row_id"] == disputed), ["0", "1"])

    def test_rejects_edited_weather_unknown_people_and_resubmission(self):
        for bad in [{"temp_max_c": "99"}, {"labeller_id": "nobody"}, {"hydrate": "2"}]:
            with self.assertRaises(ann.Rejected):
                ann.import_sheet(self.sheet("T1", edit=bad), self.root)
        ann.import_sheet(self.sheet("T1"), self.root)
        with self.assertRaises(ann.Rejected):
            ann.import_sheet(self.sheet("T1"), self.root)

    def test_new_guideline_version_allows_relabelling(self):
        self.both()
        self.approve("test-v2")
        self.assertEqual(ann.finalize(self.root)["rows"], 0)
        ann.import_sheet(self.sheet("T1", version="test-v2"), self.root)
        ann.import_sheet(self.sheet("T2", version="test-v2"), self.root)
        self.assertEqual(ann.finalize(self.root)["rows"], 6)

    def test_finalised_rows_load_in_the_trainer(self):
        from src import dataset
        self.both()
        self.approve()
        ann.finalize(self.root)
        rows, info = dataset.load(ann.paths(self.root)["dataset"])
        self.assertEqual((len(rows), info["guideline_version"]), (6, "test-v1"))


class Collector(unittest.TestCase):
    def test_one_failure_does_not_stop_and_rerun_only_fetches_missing(self):
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root)
        place = {"location_id": "a", "name": "a", "latitude": "9.0", "longitude": "7.0",
                 "climate_zone": "Aw", "climate_zone_source": "fixture"}
        write_csv(root / "data/external/locations.csv", list(place),
                  [place, dict(place, location_id="b", latitude="10.0")])
        calls = []

        def get(url):
            calls.append(url)
            return (500, b"no") if len(calls) == 1 else (200, b"{}")

        done, failed = collect_full.collect(root, date(2024, 5, 1), get=get)
        self.assertEqual((done, len(failed)), (1, 1))
        done, failed = collect_full.collect(root, date(2024, 5, 1), get=get)
        self.assertEqual((done, len(failed), len(calls)), (1, 0, 3))


if __name__ == "__main__":
    unittest.main()
