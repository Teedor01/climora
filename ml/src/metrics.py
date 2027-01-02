"""Multi-label metrics. A score with no positive examples is reported as null."""
import numpy as np

from climora_data.common import LABELS


def prf(truth, predicted, beta=1.0):
    tp = int(np.sum((truth == 1) & (predicted == 1)))
    fp = int(np.sum((truth == 0) & (predicted == 1)))
    fn = int(np.sum((truth == 1) & (predicted == 0)))
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else None
    denominator = (1 + beta**2) * tp + beta**2 * fn + fp
    f = (1 + beta**2) * tp / denominator if denominator else None
    return {"precision": precision, "recall": recall, "f1": f,
            "positives": tp + fn, "tp": tp, "fp": fp, "fn": fn}


def report(truth, predicted):
    per = {label: prf(truth[:, i], predicted[:, i]) for i, label in enumerate(LABELS)}
    scored = [m["f1"] for m in per.values() if m["positives"]]
    return {"rows": int(len(truth)), "per_label": per,
            "macro_f1": float(np.mean(scored)) if scored else None,
            "macro_f1_labels_counted": len(scored),
            "micro": prf(truth.ravel(), predicted.ravel())}


def calibration(truth, scores, bins=5):
    out = {}
    for i, label in enumerate(LABELS):
        y, p = truth[:, i], scores[:, i]
        table = []
        for low in np.linspace(0, 1, bins, endpoint=False):
            high = low + 1 / bins
            inside = (p >= low) & ((p < high) | (high >= 1))
            if inside.any():
                table.append({"from": round(float(low), 2), "to": round(float(high), 2),
                              "rows": int(inside.sum()), "mean_score": float(p[inside].mean()),
                              "positive_rate": float(y[inside].mean())})
        out[label] = {"brier": float(np.mean((p - y) ** 2)), "bins": table}
    return out


def best_threshold(truth, scores, beta):
    """Highest F-beta on validation data; ties go to the lower cut-off (more recall)."""
    best, chosen = -1.0, 0.5
    for t in np.arange(0.05, 0.96, 0.01):
        value = prf(truth, (scores >= t).astype(int), beta)["f1"] or 0.0
        if value > best + 1e-12:
            best, chosen = value, float(round(t, 2))
    return chosen
