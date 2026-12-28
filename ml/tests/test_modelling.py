"""Software tests on SYNTHETIC rows. No number produced here says anything about real performance."""
import contextlib
import importlib.util
import io
import json
import random
import shutil
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from climora_data.common import LABELS, ML, write_csv
from climora_data.merge_labels import COLUMNS

READY = all(importlib.util.find_spec(m) for m in
            ("sklearn", "catboost", "lightgbm", "onnxruntime", "skl2onnx", "onnxmltools"))


def synthetic_rows(n=200):
    rng = random.Random(1)
    rows = []
    for i in range(n):
        day = date(2000, 1, 1) + timedelta(days=i)
        low = rng.uniform(18, 27)
        row = {
            "row_id": f"loc{i % 4}_{day}", "date": str(day), "location_id": f"loc{i % 4}",
            "temp_min_c": low, "temp_max_c": low + rng.uniform(2, 12),
            "feels_like_max_c": rng.uniform(22, 45), "humidity_avg_pct": rng.uniform(10, 95),
            "humidity_max_pct": rng.uniform(50, 100), "uv_max": rng.uniform(1, 12),
            "rain_total_mm": rng.uniform(0, 40), "rain_max_hourly_mm": rng.uniform(0, 15),
            "rain_prob_max_pct": rng.uniform(0, 100), "wind_max_kmh": rng.uniform(2, 40),
            "gust_max_kmh": rng.uniform(5, 70), "climate_zone": "zone_a" if i % 4 < 2 else "zone_b",
            "month": day.month, "data_source": "synthetic:test", "data_kind": "synthetic",
            "labeller_id": "t", "annotator_ids": "a;b", "guideline_version": "test",
            "review_status": "reviewed", "comment": "",
        }
        for k, label in enumerate(LABELS):  # arbitrary noisy pattern, not advice
            row[label] = int(((i * (k + 3)) % 7 < 3) ^ (rng.random() < 0.1))
        rows.append(row)
    return rows


@unittest.skipUnless(READY, "install requirements-model.txt")
class Modelling(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src import train
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.rows = synthetic_rows()
        write_csv(cls.root / "data/processed/dataset.csv", COLUMNS, cls.rows)
        config = json.loads((ML / "model_config.json").read_text())
        config["split"]["holdout_locations"] = ["loc3"]
        (cls.root / "model_config.json").write_text(json.dumps(config))
        with contextlib.redirect_stdout(io.StringIO()):
            cls.folder = train.train(cls.root, allow_synthetic=True, model_version="t1")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def features(self):
        from climora_data.common import FEATURES
        return {f: self.rows[0][f] for f in FEATURES}

    def copy(self):
        folder = Path(tempfile.mkdtemp(dir=self.root)) / "m"
        shutil.copytree(self.folder, folder)
        return folder

    def test_synthetic_data_is_refused_by_default(self):
        from src import dataset
        with self.assertRaises(dataset.DatasetError):
            dataset.load(self.root / "data/processed/dataset.csv")
        self.assertIn("_synthetic", str(self.folder))

    def test_validation_rejects_bad_rows(self):
        from src import dataset
        path = self.root / "bad.csv"
        for change in ({"uv_max": ""}, {"uv_max": 99}, {"hydrate": 2}, {"annotator_ids": "a"}):
            rows = [dict(r) for r in self.rows[:5]]
            rows[0].update(change)
            write_csv(path, COLUMNS, rows)
            with self.assertRaises(dataset.DatasetError, msg=str(change)):
                dataset.load(path, allow_synthetic=True)

    def test_split_has_no_leakage(self):
        from src import schema, splits
        parts, _ = splits.split(self.rows, schema.load_model_config(self.root))
        for a, b in (("train", "val"), ("val", "test")):
            last = max(date.fromisoformat(r["date"]) for r in parts[a])
            first = min(date.fromisoformat(r["date"]) for r in parts[b])
            self.assertGreater((first - last).days, 3)
        self.assertNotIn("loc3", {r["location_id"] for r in parts["train"] + parts["val"]})
        self.assertIn("loc3", {r["location_id"] for r in parts["test"]})

    def test_metrics_and_thresholds(self):
        import numpy as np
        from src import metrics
        m = metrics.prf(np.array([1, 1, 0, 0]), np.array([1, 0, 1, 0]))
        self.assertEqual((m["precision"], m["recall"], m["f1"]), (0.5, 0.5, 0.5))
        self.assertIsNone(metrics.prf(np.array([0]), np.array([0]))["recall"])
        cut = metrics.best_threshold(np.array([0, 1]), np.array([0.2, 0.8]), 1)
        self.assertTrue(0.2 < cut <= 0.8)

    def test_single_class_label_stops_training(self):
        from src import train
        root = Path(tempfile.mkdtemp(dir=self.root))
        rows = [{**r, "hydrate": 1} for r in self.rows]
        write_csv(root / "data/processed/dataset.csv", COLUMNS, rows)
        shutil.copy(ML / "model_config.json", root)
        with self.assertRaisesRegex(ValueError, "one class"):
            train.train(root, allow_synthetic=True)

    def test_inference_schema_and_failures(self):
        from src.inference import InferenceError, RecommendationModel
        from src.schema import InvalidInput
        model = RecommendationModel(self.folder, allow_synthetic=True)
        out = model.recommend(self.features())
        self.assertEqual(list(out), ["labels"])
        self.assertTrue(set(out["labels"]) <= set(LABELS))
        for change in ({"uv_max": None}, {"uv_max": float("nan")}, {"climate_zone": "x"}):
            with self.assertRaises(InvalidInput, msg=str(change)):
                model.recommend({**self.features(), **change})
        with self.assertRaises(InferenceError):
            RecommendationModel(self.folder)  # synthetic model
        with self.assertRaises(InferenceError):
            RecommendationModel(self.root / "nowhere")
        broken = self.copy()
        (broken / "model.joblib").write_bytes(b"not a model")
        with self.assertRaises(InferenceError):
            RecommendationModel(broken, allow_synthetic=True)
        model.estimators = model.estimators[:-1]
        with self.assertRaises(InferenceError):
            model.recommend(self.features())

    def test_evaluation_runs_once(self):
        from src import evaluate
        folder = self.copy()
        with self.assertRaisesRegex(ValueError, "forecast"):
            evaluate.evaluate(folder, self.root, allow_synthetic=True)
        with contextlib.redirect_stdout(io.StringIO()):
            report = evaluate.evaluate(folder, self.root, True, without_forecasts=True)
        self.assertEqual(set(report["overall"]["per_label"]), set(LABELS))
        self.assertEqual(set(report["by_location_status"]), {"seen", "held_out"})
        with self.assertRaisesRegex(ValueError, "already"):
            evaluate.evaluate(folder, self.root, True, without_forecasts=True)

    def test_saved_forecast_becomes_features(self):
        from climora_data import features, save_forecast
        from src import forecasts
        root = Path(tempfile.mkdtemp(dir=self.root))
        day = date(2000, 1, 1)
        write_csv(root / "data/external/locations.csv", ["location_id", "latitude", "longitude"],
                  [{"location_id": "loc0", "latitude": 5, "longitude": 7}])
        row = {**self.rows[0], "date": str(day), "row_id": f"loc0_{day}"}
        write_csv(root / "data/processed/dataset.csv", COLUMNS, [row])
        shutil.copy(ML / "model_config.json", root)
        shutil.copy(ML / "config.json", root)
        body = (ML / "tests/fixtures/hours.json").read_bytes()
        calls = []

        def get(url):  # no network
            calls.append(url)
            return 200, body

        with contextlib.redirect_stdout(io.StringIO()):
            save_forecast.save(root, get=get, today=day)
            save_forecast.save(root, get=get, today=day)
        self.assertEqual(len(calls), 1)
        self.assertIn("api.open-meteo.com", calls[0])
        meta_path = next((root / "data/raw/forecast/loc0").glob("*.meta.json"))
        meta = json.loads(meta_path.read_text())
        meta["retrieved_at"] = "1999-12-30T07:00:00+00:00"
        meta_path.write_text(json.dumps(meta))
        with contextlib.redirect_stdout(io.StringIO()):
            out = forecasts.build(root)
        expected = features.daily_features(features.hourly_table(json.loads(body)), day)
        self.assertEqual((out[0]["lead_days"], out[0]["uv_max"]), (2, expected["uv_max"]))

    def test_agreement_and_exclusions(self):
        from climora_data.common import FINAL_LABEL_COLUMNS, RAW_LABEL_COLUMNS
        from src import agreement
        root = Path(tempfile.mkdtemp(dir=self.root))

        a = {**{c: "1" for c in LABELS}, "row_id": "r", "labeller_id": "a"}
        b = {**a, "labeller_id": "b", "hydrate": "0"}
        write_csv(root / "data/interim/labels_raw.csv", RAW_LABEL_COLUMNS, [a, b])
        write_csv(root / "data/interim/labels_final.csv", FINAL_LABEL_COLUMNS, [{**a, "hydrate": ""}])
        with contextlib.redirect_stdout(io.StringIO()):
            report = agreement.agreement(root)
        self.assertEqual(report["excluded"][0]["reason"], "unresolved disagreement")

    def test_onnx_parity_for_each_algorithm(self):
        import joblib
        from src import export_onnx, models, schema, train
        import hashlib
        zones = ["zone_a", "zone_b"]
        rows = [schema.validate(r, zones) for r in self.rows]
        x, y = schema.encode(rows, zones), schema.targets(self.rows)
        for name in models.CANDIDATES:
            folder = self.copy()
            joblib.dump({"selected": train.fit(name, x, y, 1)}, folder / "model.joblib")
            meta = json.loads((folder / "metadata.json").read_text())
            meta.update(algorithm=name, artifact_sha256=hashlib.sha256(
                (folder / "model.joblib").read_bytes()).hexdigest())
            (folder / "metadata.json").write_text(json.dumps(meta))
            with self.subTest(name):
                self.assertTrue(export_onnx.export(folder, allow_synthetic=True)["passed"])


if __name__ == "__main__":
    unittest.main()
