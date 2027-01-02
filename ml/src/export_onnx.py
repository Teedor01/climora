"""Serving option A prototype: one ONNX file per label, checked against Python scores.

PHP loading is NOT tested here. PHP must also reproduce the encoding in src/schema.py.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import onnxruntime as ort

from climora_data.common import LABELS

from .inference import RecommendationModel
from .models import scores


def convert(estimator, algorithm, width, path):
    if algorithm == "logistic_regression":
        from skl2onnx import convert_sklearn
        from skl2onnx.common.data_types import FloatTensorType
        model = convert_sklearn(estimator, initial_types=[("input", FloatTensorType([None, width]))],
                                options={"zipmap": False})
    elif algorithm == "catboost":
        estimator.save_model(str(path), format="onnx")
        return
    else:
        from onnxmltools import convert_lightgbm
        from onnxmltools.convert.common.data_types import FloatTensorType
        model = convert_lightgbm(estimator, initial_types=[("input", FloatTensorType([None, width]))],
                                 zipmap=False)
    path.write_bytes(model.SerializeToString())


def positive_scores(path, matrix):
    options = ort.SessionOptions()
    options.log_severity_level = 3  # CatBoost graphs trigger a harmless shape warning
    session = ort.InferenceSession(str(path), options, providers=["CPUExecutionProvider"])
    out = session.run(None, {session.get_inputs()[0].name: matrix})[1]
    if isinstance(out, list):  # CatBoost returns one {class: score} map per row
        return np.array([row[1] for row in out])
    return out[:, 1]


def export(folder, allow_synthetic=False, tolerance=1e-4):
    folder = Path(folder)
    model = RecommendationModel(folder, allow_synthetic)
    meta = model.metadata
    width = len(meta["columns"])
    # Probe points spread over the training range. They check software parity, not accuracy.
    rng = np.random.default_rng(0)
    bounds = [meta["training_range"].get(c, [-1.0, 1.0] if c.startswith("month") else [0.0, 1.0])
              for c in meta["columns"]]
    matrix = np.column_stack([rng.uniform(lo, hi, 200) for lo, hi in bounds]).astype(np.float32)
    expected = scores(model.estimators, matrix)
    target = folder / "onnx"
    target.mkdir(exist_ok=True)
    worst = {}
    for i, label in enumerate(LABELS):
        path = target / f"{label}.onnx"
        convert(model.estimators[i], meta["algorithm"], width, path)
        worst[label] = float(np.max(np.abs(positive_scores(path, matrix) - expected[:, i])))
    result = {"max_abs_difference": worst, "passed": max(worst.values()) <= tolerance,
              "php_tested": False}
    (target / "parity.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    if not result["passed"]:
        raise ValueError(f"ONNX scores differ from Python: {worst}")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_folder", type=Path)
    try:
        print(export(parser.parse_args().model_folder))
    except (ValueError, RuntimeError) as error:
        sys.exit(f"Stopped: {error}")
