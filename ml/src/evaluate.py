"""The one-time test report. Refuses to run twice for the same model."""
import argparse
import json
import sys
from pathlib import Path

import joblib
import numpy as np

from climora_data.common import FEATURES, LABELS, ML, read_csv

from . import dataset, metrics, models, schema

# Default warning thresholds from docs/02-architecture/backend-architecture.md (assumptions).
# Evaluation comparison only: never labels, never features. The alert rain rule needs a
# 4-hour total, which daily rows do not have, so rain is not compared.
ALERTS = {
    "heat": ("feels_like_max_c", 35, "heat_precaution"),
    "uv": ("uv_max", 8, "sun_protection"),
    "strong_wind": ("gust_max_kmh", 50, "rain_wind_precaution"),
}


def score_rows(rows, estimators, cuts, zones):
    score = models.scores(estimators, schema.encode(rows, zones))
    return score, (score >= np.array([cuts[label] for label in LABELS])).astype(int)


def groups(rows, truth, predicted, key):
    out = {}
    for name in sorted({key(r) for r in rows}):
        mask = np.array([key(r) == name for r in rows])
        out[name] = metrics.report(truth[mask], predicted[mask])
    return out


def alert_comparison(rows, predicted):
    out = {}
    for name, (feature, limit, label) in ALERTS.items():
        column = predicted[:, LABELS.index(label)]
        met = [r[feature] >= limit for r in rows]
        out[name] = {
            "label": label,
            "threshold_met_label_missing": [r["row_id"] for r, m, p in zip(rows, met, column) if m and not p],
            "label_predicted_threshold_not_met": sum(bool(p) and not m for m, p in zip(met, column)),
        }
    return out


def forecasts(path, rows, estimators, cuts, zones, leads):
    """Same location-days and labels, with features rebuilt from earlier forecasts."""
    by_id = {r["row_id"]: r for r in rows}
    table = read_csv(path)
    out = {}
    for lead in leads:
        matched, past = [], []
        for f in table:
            if f["lead_days"] != str(lead) or f["row_id"] not in by_id:
                continue
            try:
                past.append(schema.validate(f, zones))
            except schema.InvalidInput:
                continue
            matched.append(by_id[f["row_id"]])
        entry = {"matched_rows": len(matched), "test_rows": len(rows)}
        if matched:
            truth = schema.targets(matched)
            entry["forecast"] = metrics.report(truth, score_rows(past, estimators, cuts, zones)[1])
            entry["historical_same_rows"] = metrics.report(
                truth, score_rows(matched, estimators, cuts, zones)[1])
        out[str(lead)] = entry
    return out


def evaluate(folder, root=ML, allow_synthetic=False, without_forecasts=False):
    folder = Path(folder)
    target = folder / "test_report.json"
    if target.exists():
        raise ValueError("The test set has already been used for this model.")
    meta = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))
    config = schema.load_model_config(root)
    rows, info = dataset.load(root / "data/processed/dataset.csv", allow_synthetic)
    if info["sha256"] != meta["dataset"]["sha256"]:
        raise ValueError("The dataset has changed since this model was trained.")
    if not info["synthetic"] and not config["acceptance_criteria_ref"]:
        raise ValueError("Agree acceptance criteria with QA first, then set acceptance_criteria_ref.")
    forecast_path = root / "data/processed/forecast_features.csv"
    if not forecast_path.exists() and not without_forecasts:
        raise ValueError("No forecast features. Run src.forecasts, or pass --without-forecasts.")
    wanted = set(meta["split"]["test_row_ids"])
    test = [r for r in rows if r["row_id"] in wanted]
    bundle = joblib.load(folder / "model.joblib")
    zones = meta["zones"]
    truth = schema.targets(test)
    score, predicted = score_rows(test, bundle["selected"], meta["thresholds"], zones)
    _, base = score_rows(test, bundle["baseline"], meta["baseline_thresholds"], zones)
    held = set(meta["split"]["holdout_locations"])
    rainy = set(config["rainy_months"])
    result = {
        "synthetic": info["synthetic"], "model_version": meta["model_version"],
        "algorithm": meta["algorithm"],
        "acceptance_criteria_ref": config["acceptance_criteria_ref"],
        "overall": metrics.report(truth, predicted),
        "baseline_logistic_regression": metrics.report(truth, base),
        "by_climate_zone": groups(test, truth, predicted, lambda r: r["climate_zone"]),
        "by_season": groups(test, truth, predicted,
                            lambda r: "rainy" if int(r["month"]) in rainy else "dry"),
        "by_location_status": groups(test, truth, predicted,
                                     lambda r: "held_out" if r["location_id"] in held else "seen"),
        "calibration": metrics.calibration(truth, score),
        "missed_safety": {label: [r["row_id"] for r, t, p in zip(
            test, truth[:, LABELS.index(label)], predicted[:, LABELS.index(label)]) if t and not p]
            for label in config["safety_labels"]},
        "alert_comparison": alert_comparison(test, predicted),
        "forecasts": forecasts(forecast_path, test, bundle["selected"], meta["thresholds"], zones,
                               config["forecast_lead_days"]) if forecast_path.exists()
        else "not evaluated",
    }
    target.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"Wrote {target}")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_folder", type=Path)
    parser.add_argument("--allow-synthetic", action="store_true")
    parser.add_argument("--without-forecasts", action="store_true")
    args = parser.parse_args()
    try:
        evaluate(args.model_folder, allow_synthetic=args.allow_synthetic,
                 without_forecasts=args.without_forecasts)
    except (ValueError, OSError) as error:
        sys.exit(f"Stopped: {error}")
