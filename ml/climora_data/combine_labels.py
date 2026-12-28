"""Combine two annotators' filled copies of the sheet. Humans settle disagreements."""
import argparse
from pathlib import Path

from .common import FINAL_LABEL_COLUMNS, LABELS, ML, RAW_LABEL_COLUMNS, read_csv, write_csv


def kappa(pairs):
    n = len(pairs)
    observed = sum(a == b for a, b in pairs) / n
    p, q = (sum(x[i] == "1" for x in pairs) / n for i in (0, 1))
    expected = p * q + (1 - p) * (1 - q)
    return None if expected == 1 else (observed - expected) / (1 - expected)


def combine(sheet_a, sheet_b, root=ML):
    interim = root / "data/interim"
    for name in ("labels_raw.csv", "labels_final.csv"):
        if (interim / name).exists():
            raise SystemExit(f"{interim / name} already exists; not overwriting it.")
    sheets = []
    for path in (sheet_a, sheet_b):
        rows = read_csv(path)
        answers = {r["row_id"]: r for r in rows}
        if not rows or len(answers) != len(rows):
            raise SystemExit(f"{path}: empty, or has duplicate row_id values")
        for r in rows:
            bad = [c for c in LABELS if r.get(c) not in ("0", "1")]
            bad += [c for c in ("labeller_id", "guideline_version") if not r.get(c)]
            if bad:
                raise SystemExit(f"{path}: {r['row_id']} has missing or invalid {bad}")
        sheets.append(answers)
    a, b = sheets
    if a.keys() != b.keys():
        raise SystemExit("The two sheets do not cover the same rows.")
    final, disagreements = [], []
    for row_id in sorted(a):
        if a[row_id]["labeller_id"] == b[row_id]["labeller_id"]:
            raise SystemExit(f"{row_id}: both answers have the same labeller_id")
        if a[row_id]["guideline_version"] != b[row_id]["guideline_version"]:
            raise SystemExit(f"{row_id}: answers use different guideline versions")
        row = {"row_id": row_id, "guideline_version": a[row_id]["guideline_version"]}
        for label in LABELS:
            x, y = a[row_id][label], b[row_id][label]
            row[label] = x if x == y else ""
            if x != y:
                disagreements.append({"row_id": row_id, "label": label,
                                      "answer_a": x, "answer_b": y})
        final.append(row)
    write_csv(interim / "labels_raw.csv", RAW_LABEL_COLUMNS,
              [s[r] for r in sorted(a) for s in sheets])
    write_csv(interim / "disagreements.csv", ["row_id", "label", "answer_a", "answer_b"], disagreements)
    write_csv(interim / "labels_final.csv", FINAL_LABEL_COLUMNS, final)
    for label in LABELS:
        pairs = [(a[r][label], b[r][label]) for r in a]
        same = 100 * sum(x == y for x, y in pairs) / len(pairs)
        score = kappa(pairs)
        print(f"{label}: agreement {same:.0f}%, kappa {'n/a' if score is None else round(score, 2)}")
    print(f"{len(disagreements)} disagreements to resolve in labels_final.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet_a", type=Path)
    parser.add_argument("sheet_b", type=Path)
    args = parser.parse_args()
    combine(args.sheet_a, args.sheet_b)
