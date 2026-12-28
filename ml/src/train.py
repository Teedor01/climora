"""Fit all candidates on train, tune cut-offs on validation, save the best. Test is not scored."""
import argparse
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from importlib.metadata import version

import joblib
import numpy as np

from climora_data.common import LABELS, ML

from . import dataset, metrics, models, schema, splits


def fit(name, x, y, seed):
    return [models.build(name, seed).fit(x, y[:, i]) for i in range(len(LABELS))]


def train(root=ML, allow_synthetic=False, model_version=None):
    config = schema.load_model_config(root)
    rows, info = dataset.load(root / "data/processed/dataset.csv", allow_synthetic)
    parts, split_info = splits.split(rows, config)
    if len(parts["train"]) < config["min_train_rows"]:
        raise ValueError(f"Only {len(parts['train'])} training rows; need {config['min_train_rows']}.")
    zones = sorted({r["climate_zone"] for r in parts["train"]})
    for r in parts["val"] + parts["test"]:
        if r["climate_zone"] not in zones:
            raise ValueError(f"climate_zone {r['climate_zone']!r} is not in the training split.")
    x = {k: schema.encode(parts[k], zones) for k in ("train", "val")}
    y = {k: schema.targets(parts[k]) for k in ("train", "val")}
    # A label with one class cannot be learned, and a partial model is an inference failure.
    single = [label for i, label in enumerate(LABELS) if len(set(y["train"][:, i])) < 2]
    if single:
        raise ValueError(f"Cannot train: only one class in the training split for {single}.")

    results, fitted = {}, {}
    for name in models.CANDIDATES:
        estimators = fit(name, x["train"], y["train"], config["seed"])
        score = models.scores(estimators, x["val"])
        cuts = [metrics.best_threshold(y["val"][:, i], score[:, i], config["threshold_beta"])
                for i in range(len(LABELS))]
        results[name] = metrics.report(y["val"], (score >= np.array(cuts)).astype(int))
        results[name]["thresholds"] = dict(zip(LABELS, cuts))
        fitted[name] = estimators
    # max() keeps the first of equal values, so ties go to the simpler model.
    selected = max(models.CANDIDATES, key=lambda n: results[n]["macro_f1"] or 0)

    stamp = model_version or datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    folder = root / "models" / ("_synthetic" if info["synthetic"] else "") / stamp
    folder.mkdir(parents=True, exist_ok=False)
    artifact = folder / "model.joblib"
    joblib.dump({"selected": fitted[selected], "baseline": fitted["logistic_regression"]}, artifact)
    metadata = {
        "model_version": stamp, "algorithm": selected, "synthetic": info["synthetic"],
        "labels": LABELS, "zones": zones, "columns": schema.column_names(zones),
        "thresholds": results[selected]["thresholds"],
        "baseline_thresholds": results["logistic_regression"]["thresholds"],
        "training_range": {n: [float(min(r[n] for r in parts["train"])),
                               float(max(r[n] for r in parts["train"]))] for n in schema.NUMERIC},
        "dataset": info, "split": split_info,
        "artifact_sha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
        "versions": {"python": platform.python_version(), **{
            p: version(p) for p in ("numpy", "scikit-learn", "catboost", "lightgbm")}},
    }
    (folder / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    (folder / "validation_report.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Selected {selected} on validation data. Saved to {folder}")
    return folder


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-synthetic", action="store_true", help="software testing only")
    try:
        train(allow_synthetic=parser.parse_args().allow_synthetic)
    except (ValueError, FileExistsError) as error:
        sys.exit(f"Stopped: {error}")
