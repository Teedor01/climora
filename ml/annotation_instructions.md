# Annotation workflow (coordinator)

## Before starting

1. Decision owners approve the guideline (OD-27). Record `approved_guideline_version`, `approved_by` and `approved_on` in `annotation_approval.json`. Without all three, `finalize` produces no rows.
2. Register real people in `data/interim/annotation/annotators.csv`: `annotator_id,name,role` where role is `annotator` or `third_reviewer`.

## Batches

`batch_000` is a 100-row calibration batch. The other batches have up to 250 rows. Every batch mixes locations and months, so partial progress is still representative. Each batch has two sheets with the same rows in different orders, in `data/interim/annotation/sheets/`. Give each annotator only their own sheet. The same two people need not do every batch.

Label `batch_000` first, only after OD-27 approval, and review agreement per label. If the guideline changes afterwards, approve a new version: answers given under an older version stay on file but do not count, and those rows must be labelled again with the new version in `guideline_version`.

### Passing `batch_000`

Proposed minimum, to be confirmed with the OD-27 approval. Read the figures from `agreement_report.json`:

- Every label needs at least **80% agreement** and **Cohen's kappa of 0.60**.
- If a label's positive share is above 0.90 or below 0.10, kappa is unreliable. Require **90% agreement** instead and decide whether the label is still useful (check this for `sun_protection`).
- If any label fails, revise the guideline, approve a new version and relabel `batch_000` before starting other batches.

Also compare `seek_shade` with `sun_protection`, and `heat_precaution` with `hydrate`, to see how often each pair gets the same answer.

### Annotator IDs

Annotators put their registered ID in `labeller_id`. `annotator_ids` appears only in `label_audit.csv` and is filled by the pipeline.



## Commands (run from `ml/`)

```bash
python -m climora_data.annotation import path/to/filled_sheet.csv
python -m climora_data.annotation status
python -m climora_data.annotation adjudicate path/to/filled_adjudication.csv
python -m climora_data.annotation finalize
python -m climora_data.report
```

- `import` keeps an unchanged copy in `data/raw/annotations/`, rejects edited weather values, and never replaces an earlier answer. Unlabelled rows may be left blank and submitted later.
- Agreement (`agreement_report.json`) is computed from the original submissions, so discussion cannot change it.
- Disagreements appear in `adjudication_queue.csv`. Copy it, fill `method` (`consensus` or `third_reviewer`), `reviewer_id`, `decision`, `rationale` and `decided_on`, then run `adjudicate`. A third reviewer must be registered and must not have annotated the row. Rows left undecided are excluded.
- `finalize` writes `data/processed/dataset.csv` (the 29 columns) and `label_audit.csv`. In the dataset, `labeller_id` lists the annotators and any third reviewer. `comment` is left empty; comments stay in the raw submissions.

Do not run `batches` again once labels exist; it refuses.
