"""Annotation workflow: batches, import, agreement, adjudication and finalise.

Nothing here assigns a label. Every label comes from a file a person submits.

    python -m climora_data.annotation batches
    python -m climora_data.annotation import path/to/filled_sheet.csv
    python -m climora_data.annotation status
    python -m climora_data.annotation adjudicate path/to/filled_adjudication.csv
    python -m climora_data.annotation finalize
"""
import argparse
import hashlib
import json
import random
import shutil
import sys
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path

from .build_from_probe import EXPECTED_HEADER
from .combine_labels import kappa
from .common import LABELS, ML, read_csv, write_csv
from .full import NUMERIC

CALIBRATION, BATCH, SEED = 100, 250, 2026
RAW_COLUMNS = ["row_id", "batch_id", *LABELS, "labeller_id", "guideline_version", "comment",
               "submitted_at_utc", "source_file"]
ADJUDICATION = ["row_id", "label", "answer_a", "answer_b", "method", "reviewer_id",
                "decision", "rationale", "decided_on", "guideline_version"]
AUDIT = ["row_id", "annotator_ids", "third_reviewer_id", "disputed_labels",
         "guideline_version", "batch_id"]
METHODS = ("consensus", "third_reviewer")


class Rejected(ValueError):
    pass


def paths(root):
    base = root / "data/interim/annotation"
    return {"base": base, "raw": root / "data/raw/annotations",
            "annotators": base / "annotators.csv", "manifest": base / "batch_manifest.csv",
            "labels_raw": base / "labels_raw.csv", "queue": base / "adjudication_queue.csv",
            "decisions": base / "adjudication_records.csv",
            "agreement": base / "agreement_report.json", "status": base / "progress.csv",
            "examples": root / "data/interim/weather_examples.csv",
            "dataset": root / "data/processed/dataset.csv",
            "approval": root / "annotation_approval.json"}


def _optional(path):
    return read_csv(path) if path.is_file() else []


def assign_batches(rows):
    """Deal each location-month stratum across batches so every batch is a fair mix."""
    rng = random.Random(SEED)
    strata = defaultdict(list)
    for r in rows:
        strata[(r["location_id"], r["date"][5:7])].append(r)
    keys = sorted(strata)
    for key in keys:
        rng.shuffle(strata[key])
    ordered, depth = [], 0
    while len(ordered) < len(rows):
        layer = [strata[k][depth] for k in keys if depth < len(strata[k])]
        rng.shuffle(layer)
        ordered += layer
        depth += 1
    batches = [ordered[:CALIBRATION]]
    batches += [ordered[i:i + BATCH] for i in range(CALIBRATION, len(ordered), BATCH)]
    return [b for b in batches if b]


def make_batches(root=ML):
    p = paths(root)
    if _optional(p["labels_raw"]):
        raise Rejected("Labels already exist. Re-batching would break the audit trail.")
    batches = assign_batches(read_csv(p["examples"]))
    manifest = []
    for number, rows in enumerate(batches):
        batch_id = f"batch_{number:03d}"
        for seat in (1, 2):  # each seat sees its own row order
            shuffled = rows[:]
            random.Random(SEED + number * 10 + seat).shuffle(shuffled)
            write_csv(p["base"] / "sheets" / f"{batch_id}_annotator_{seat}.csv",
                      EXPECTED_HEADER, shuffled)
        manifest += [{"row_id": r["row_id"], "batch_id": batch_id} for r in rows]
    write_csv(p["manifest"], ["row_id", "batch_id"], manifest)
    if not p["annotators"].is_file():
        write_csv(p["annotators"], ["annotator_id", "name", "role"], [])
    write_csv(p["labels_raw"], RAW_COLUMNS, [])
    write_csv(p["decisions"], ADJUDICATION, [])
    write_csv(p["queue"], ADJUDICATION, [])
    refresh(root)
    return len(batches)


def _people(p):
    return {r["annotator_id"]: r["role"] for r in _optional(p["annotators"])}


def _same(column, a, b):
    """Spreadsheets rewrite 24.0 as 24; compare numbers as numbers."""
    if column in NUMERIC or column == "month":
        try:
            return float(a) == float(b)
        except ValueError:
            return False
    return a == b


def import_sheet(sheet, root=ML, now=None):
    p = paths(root)
    examples = {r["row_id"]: r for r in read_csv(p["examples"])}
    batch_of = {r["row_id"]: r["batch_id"] for r in read_csv(p["manifest"])}
    people = _people(p)
    existing = read_csv(p["labels_raw"])
    given = defaultdict(set)
    for r in existing:
        given[(r["row_id"], r["guideline_version"])].add(r["labeller_id"])
    new, errors, seen = [], [], set()
    for r in read_csv(sheet):
        row_id = r.get("row_id", "")
        answers = [r.get(c, "") for c in LABELS]
        if not any(answers):
            continue  # not labelled yet
        if row_id not in batch_of or row_id in seen:
            errors.append(f"{row_id}: unknown or repeated row_id")
            continue
        seen.add(row_id)
        who, version = r.get("labeller_id", ""), r.get("guideline_version", "")
        if people.get(who) != "annotator":
            errors.append(f"{row_id}: '{who}' is not registered as an annotator")
        if not version:
            errors.append(f"{row_id}: guideline_version is blank")
        if any(a not in ("0", "1") for a in answers):
            errors.append(f"{row_id}: all seven labels must be 0 or 1")
        if who in given[(row_id, version)]:
            errors.append(f"{row_id}: {who} already submitted this row; originals are never replaced")
        elif len(given[(row_id, version)]) >= 2:
            errors.append(f"{row_id}: already has two independent annotations")
        # The date is identified by row_id, so spreadsheet date reformatting is ignored.
        changed = [c for c in ["location_id", *NUMERIC, "climate_zone"]
                   if not _same(c, r.get(c, ""), examples[row_id][c])]
        if changed:
            errors.append(f"{row_id}: weather columns were edited: {changed}")
        new.append({**{c: r.get(c, "") for c in RAW_COLUMNS}, "batch_id": batch_of[row_id]})
    if errors:
        raise Rejected("Sheet rejected, nothing imported:\n" + "\n".join(errors[:30]))
    if not new:
        raise Rejected("No labelled rows in this sheet.")
    digest = hashlib.sha256(Path(sheet).read_bytes()).hexdigest()
    p["raw"].mkdir(parents=True, exist_ok=True)
    stored = p["raw"] / f"{digest[:16]}_{Path(sheet).name}"
    shutil.copyfile(sheet, stored)
    stamp = (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")
    for r in new:
        r.update(submitted_at_utc=stamp, source_file=stored.relative_to(root).as_posix())
    write_csv(p["labels_raw"], RAW_COLUMNS, existing + new)
    refresh(root)
    return len(new)


def active_version(p):
    """The approved guideline, or before approval the most recently submitted one."""
    submitted = _optional(p["labels_raw"])
    return approved_version(p) or (submitted[-1]["guideline_version"] if submitted else None)


def paired(p):
    """Answers under the active version only; older ones stay on file."""
    version, raw = active_version(p), defaultdict(list)
    for r in _optional(p["labels_raw"]):
        if r["guideline_version"] == version:
            raw[r["row_id"]].append(r)
    for answers in raw.values():
        answers.sort(key=lambda a: a["labeller_id"])
    return raw


def decisions_for(p):
    version = active_version(p)
    return {(d["row_id"], d["label"]): d for d in _optional(p["decisions"])
            if d["guideline_version"] == version}


def refresh(root=ML):
    """Recompute agreement (always from untouched originals), the queue and progress."""
    p = paths(root)
    raw = paired(p)
    pairs = [v for v in raw.values() if len(v) == 2]
    report = {"doubly_labelled_rows": len(pairs), "measured_from": "original independent submissions",
              "labels": {}}
    for label in LABELS:
        answers = [(a[label], b[label]) for a, b in pairs]
        report["labels"][label] = None if not answers else {
            "agreement": sum(a == b for a, b in answers) / len(answers),
            "kappa": kappa(answers),
            "positive_share": sum((a == "1") + (b == "1") for a, b in answers) / (2 * len(answers))}
    p["agreement"].parent.mkdir(parents=True, exist_ok=True)
    p["agreement"].write_text(json.dumps(report, indent=2), encoding="utf-8")
    decided = decisions_for(p)
    queue = [{"row_id": a["row_id"], "label": label, "answer_a": a[label], "answer_b": b[label],
              "guideline_version": a["guideline_version"]}
             for a, b in sorted(pairs, key=lambda v: v[0]["row_id"]) for label in LABELS
             if a[label] != b[label] and (a["row_id"], label) not in decided]
    write_csv(p["queue"], ADJUDICATION, queue)
    final = {r["row_id"] for r in resolve(root)[0]}
    open_rows = {q["row_id"] for q in queue}
    progress = defaultdict(lambda: dict.fromkeys(
        ["rows", "no_annotation", "one_annotation", "awaiting_adjudication", "complete"], 0))
    for m in _optional(p["manifest"]):
        row_id, batch = m["row_id"], progress[m["batch_id"]]
        batch["rows"] += 1
        count = len(raw.get(row_id, []))
        if row_id in final:
            batch["complete"] += 1
        elif row_id in open_rows:
            batch["awaiting_adjudication"] += 1
        elif count < 2:
            batch["no_annotation" if count == 0 else "one_annotation"] += 1
    write_csv(p["status"], ["batch_id", "rows", "no_annotation", "one_annotation",
                            "awaiting_adjudication", "complete"],
              [{"batch_id": k, **v} for k, v in sorted(progress.items())])
    return report


def adjudicate(sheet, root=ML):
    p = paths(root)
    raw = paired(p)
    people = _people(p)
    open_items = {(q["row_id"], q["label"]): q for q in read_csv(p["queue"])}
    new, errors = [], []
    for r in read_csv(sheet):
        if not r.get("decision"):
            continue  # unresolved: stays excluded
        key = (r.get("row_id"), r.get("label"))
        if key not in open_items:
            errors.append(f"{key}: not an open disagreement")
            continue
        answers = raw[key[0]]
        if r["decision"] not in ("0", "1"):
            errors.append(f"{key}: decision must be 0 or 1")
        if r.get("method") not in METHODS:
            errors.append(f"{key}: method must be one of {METHODS}")
        if r.get("method") == "third_reviewer" and (
                people.get(r.get("reviewer_id")) != "third_reviewer"
                or r["reviewer_id"] in {a["labeller_id"] for a in answers}):
            errors.append(f"{key}: needs a registered third reviewer who did not annotate the row")
        if not r.get("rationale"):
            errors.append(f"{key}: rationale is required")
        try:
            date.fromisoformat(r.get("decided_on", ""))
        except ValueError:
            errors.append(f"{key}: decided_on must be YYYY-MM-DD")
        new.append({**open_items.pop(key), **{c: r.get(c, "") for c in ADJUDICATION[4:-1]}})
    if errors:
        raise Rejected("Adjudication rejected:\n" + "\n".join(errors[:30]))
    write_csv(p["decisions"], ADJUDICATION, read_csv(p["decisions"]) + new)
    refresh(root)
    return len(new)


def approved_version(p):
    if not p["approval"].is_file():
        return None
    a = json.loads(p["approval"].read_text(encoding="utf-8-sig"))
    if all(a.get(k) for k in ("approved_guideline_version", "approved_by", "approved_on")):
        return a["approved_guideline_version"]
    return None


def resolve(root=ML):
    """(final rows, audit rows) for examples that passed every gate."""
    p = paths(root)
    version = approved_version(p)
    if version is None or not p["examples"].is_file():
        return [], []
    raw = paired(p)
    decisions = decisions_for(p)
    batch_of = {r["row_id"]: r["batch_id"] for r in _optional(p["manifest"])}
    rows, audit = [], []
    for r in read_csv(p["examples"]):
        answers = raw.get(r["row_id"], [])
        if len(answers) != 2:
            continue
        a, b = answers
        disputed = [c for c in LABELS if a[c] != b[c]]
        if any((r["row_id"], c) not in decisions for c in disputed):
            continue
        labels = {c: a[c] if c not in disputed else decisions[(r["row_id"], c)]["decision"]
                  for c in LABELS}
        third = sorted({decisions[(r["row_id"], c)]["reviewer_id"] for c in disputed
                        if decisions[(r["row_id"], c)]["method"] == "third_reviewer"})
        ids = [a["labeller_id"], b["labeller_id"]]
        rows.append({**r, **labels, "labeller_id": ";".join(ids + third),
                     "guideline_version": version, "review_status": "reviewed",
                     "comment": ""})
        audit.append({"row_id": r["row_id"], "annotator_ids": ";".join(ids),
                      "third_reviewer_id": ";".join(third),
                      "disputed_labels": ";".join(disputed), "guideline_version": version,
                      "batch_id": batch_of.get(r["row_id"], "")})
    return rows, audit


def finalize(root=ML):
    p = paths(root)
    refresh(root)
    rows, audit = resolve(root)
    write_csv(p["dataset"], EXPECTED_HEADER, rows)
    write_csv(p["dataset"].parent / "label_audit.csv", AUDIT, audit)
    info = {"rows": len(rows), "approved_guideline_version": approved_version(p),
            "sha256": hashlib.sha256(p["dataset"].read_bytes()).hexdigest(),
            "weather_examples_sha256": hashlib.sha256(p["examples"].read_bytes()).hexdigest(),
            "training_ready_size_reached": len(rows) >= 5000,
            "credit": "Weather data by Open-Meteo.com (CC BY 4.0)"}
    (p["dataset"].parent / "dataset_info.json").write_text(json.dumps(info, indent=2),
                                                           encoding="utf-8")
    return info


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["batches", "import", "status", "adjudicate", "finalize"])
    parser.add_argument("file", nargs="?", type=Path)
    args = parser.parse_args()
    try:
        if args.command in ("import", "adjudicate") and not args.file:
            raise Rejected("Give the filled file.")
        if args.command == "batches":
            print(f"{make_batches()} batches written")
        elif args.command == "import":
            print(f"{import_sheet(args.file)} annotations imported")
        elif args.command == "adjudicate":
            print(f"{adjudicate(args.file)} decisions recorded")
        elif args.command == "status":
            report = refresh()
            print(f"{report['doubly_labelled_rows']} rows doubly labelled; see "
                  "data/interim/annotation/progress.csv")
        else:
            print(finalize())
    except (Rejected, OSError) as error:
        sys.exit(f"Stopped: {error}")
