"""Load a saved model and score one location-day. There is no rule-based fallback."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import joblib
import numpy as np

from climora_data.common import LABELS

from . import models, schema


class InferenceError(RuntimeError):
    pass


class RecommendationModel:
    """Load only model folders you trust: joblib files can run code when loaded."""

    def __init__(self, folder, allow_synthetic=False):
        folder = Path(folder)
        try:
            self.metadata = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
            artifact = folder / "model.joblib"
            if hashlib.sha256(artifact.read_bytes()).hexdigest() != self.metadata["artifact_sha256"]:
                raise InferenceError("model file does not match its recorded checksum")
            if self.metadata["labels"] != LABELS:
                raise InferenceError("model label set differs from the code")
            if self.metadata["synthetic"] and not allow_synthetic:
                raise InferenceError("refusing a model trained on synthetic data")
            self.estimators = joblib.load(artifact)["selected"]
        except InferenceError:
            raise
        except Exception as error:
            raise InferenceError(f"model unavailable: {error}") from error

    def score(self, features):
        """{label: score}. Backend-side only; never send these to the app."""
        zones = self.metadata["zones"]
        matrix = schema.encode([schema.validate(features, zones)], zones)
        try:
            result = models.scores(self.estimators, matrix)[0]
        except Exception as error:
            raise InferenceError(f"prediction failed: {error}") from error
        if len(result) != len(LABELS) or not np.all(np.isfinite(result)) \
                or not np.all((result >= 0) & (result <= 1)):
            raise InferenceError("model output is incomplete or invalid")
        return {label: float(v) for label, v in zip(LABELS, result)}

    def recommend(self, features):
        """{"labels": [...]}. An empty list is valid and does not mean conditions are safe."""
        score = self.score(features)
        cuts = self.metadata["thresholds"]
        return {"labels": [label for label in LABELS if score[label] >= cuts[label]]}

    def outside_training_range(self, features):
        clean = schema.validate(features, self.metadata["zones"])
        return [n for n, (low, high) in self.metadata["training_range"].items()
                if not low <= clean[n] <= high]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reads a feature JSON object from stdin.")
    parser.add_argument("model_folder", type=Path)
    args = parser.parse_args()
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            raise schema.InvalidInput("input must be a JSON object")
        print(json.dumps(RecommendationModel(args.model_folder).recommend(payload)))
    except (InferenceError, ValueError) as error:
        print(json.dumps({"error": "inference_failed"}))
        print(error, file=sys.stderr)
        sys.exit(1)
