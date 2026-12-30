"""Merge reviewed labels into data/processed/dataset.csv. Any invalid row stops the merge."""
import hashlib
import json
from collections import defaultdict

from .common import (FEATURES, LABELS, ML, WEATHER_COLUMNS, read_csv, write_csv)

COLUMNS = [*WEATHER_COLUMNS, *LABELS, "labeller_id", "annotator_ids",
           "guideline_version", "review_status", "comment"]


def merge(root=ML):
    interim = root / "data/interim"
    weather_rows = read_csv(interim / "weather_daily.csv")
    weather = {r["row_id"]: r for r in weather_rows}
    sheet = {r["row_id"]: r for r in read_csv(interim / "labelling_sheet.csv")}
    final = read_csv(interim / "labels_final.csv")
    raw = defaultdict(list)
    for row in read_csv(interim / "labels_raw.csv"):
        raw[row["row_id"]].append(row)

    errors, rows, seen, skipped = [], [], set(), 0
    if len(weather) != len(weather_rows):
        errors.append("weather_daily.csv has duplicate row_id values")
    for label in final:
        row_id = label.get("row_id", "")
        if row_id in seen:
            errors.append(f"{row_id}: duplicate in labels_final.csv")
            continue
        seen.add(row_id)
        if label.get("review_status", "").lower() != "reviewed":
            skipped += 1
            continue
        if row_id not in weather or row_id not in sheet:
            errors.append(f"{row_id}: not in weather_daily.csv and labelling_sheet.csv")
            continue
        values = weather[row_id]
        changed = [c for c in WEATHER_COLUMNS if values.get(c) != sheet[row_id].get(c)]
        if changed:
            errors.append(f"{row_id}: weather changed since labelling: {changed}")
        blank = [c for c in WEATHER_COLUMNS if not values.get(c)]
        blank += [c for c in ("labeller_id", "guideline_version") if not label.get(c)]
        if blank:
            errors.append(f"{row_id}: missing {blank}")
        answers = raw.get(row_id, [])
        ids = sorted({a.get("labeller_id", "") for a in answers} - {""})
        if len(answers) != 2 or len(ids) != 2:
            errors.append(f"{row_id}: needs exactly two answers from two labellers in labels_raw.csv")
        for who, answer in [("final", label), *[("raw", a) for a in answers]]:
            bad = [c for c in LABELS if answer.get(c) not in ("0", "1")]
            if bad:
                errors.append(f"{row_id}: {who} labels must be 0 or 1: {bad}")
        rows.append({**values, **{c: label.get(c, "") for c in COLUMNS if c not in values},
                     "annotator_ids": ";".join(ids), "review_status": "reviewed"})

    if errors:
        raise SystemExit("Merge rejected, nothing written:\n" + "\n".join(errors))
    path = root / "data/processed/dataset.csv"
    write_csv(path, COLUMNS, sorted(rows, key=lambda r: r["row_id"]))
    info = {"rows": len(rows), "unreviewed_rows_left_out": skipped,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "credit": "Weather data by Open-Meteo.com (CC BY 4.0)"}
    (path.parent / "dataset_info.json").write_text(json.dumps(info, indent=2))
    print(f"{len(rows)} rows merged; {skipped} unreviewed rows left out.")
    return info


if __name__ == "__main__":
    merge()
