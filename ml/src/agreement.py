"""Save inter-annotator agreement and every excluded row with its reason."""
import json
import sys
from collections import defaultdict

from climora_data.combine_labels import kappa
from climora_data.common import LABELS, ML, read_csv


def agreement(root=ML):
    interim = root / "data/interim"
    raw = defaultdict(list)
    for row in read_csv(interim / "labels_raw.csv"):
        raw[row["row_id"]].append(row)
    pairs = [sorted(v, key=lambda r: r["labeller_id"]) for v in raw.values() if len(v) == 2]
    if not pairs:
        raise ValueError("No doubly labelled rows.")
    labels = {}
    for label in LABELS:
        answers = [(a[label], b[label]) for a, b in pairs]
        labels[label] = {"agreement": sum(a == b for a, b in answers) / len(answers),
                         "kappa": kappa(answers),
                         "positive_answers": sum((a == "1") + (b == "1") for a, b in answers)}
    final = {r["row_id"]: r for r in read_csv(interim / "labels_final.csv")}
    excluded = []
    for row_id in sorted(raw):
        row = final.get(row_id)
        if row and row.get("review_status", "").lower() == "reviewed":
            continue
        if not row:
            reason = "not in labels_final.csv"
        elif any(row.get(label) not in ("0", "1") for label in LABELS):
            reason = "unresolved disagreement"
        else:
            reason = "not reviewed"
        excluded.append({"row_id": row_id, "reason": reason,
                         "comment": (row or {}).get("comment", "")})
    result = {"doubly_labelled_rows": len(pairs), "labels": labels,
              "excluded_rows": len(excluded), "excluded": excluded}
    (interim / "agreement_report.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"{len(pairs)} doubly labelled rows, {len(excluded)} excluded.")
    return result


if __name__ == "__main__":
    try:
        agreement()
    except (ValueError, OSError, KeyError) as error:
        sys.exit(f"Stopped: {error}")
