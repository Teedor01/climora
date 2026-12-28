# Climora pilot annotation instructions

**Status:** preparation only. Formal annotation must wait for OD-27 approval and an approved guideline version.

## Files

- `data/interim/annotation_sheets/annotator_1_sheet.csv`
- `data/interim/annotation_sheets/annotator_2_sheet.csv`
- `data/interim/annotation_tracking.csv`
- `data/interim/labels_raw.csv`

Each annotator receives one separate sheet. The sheets have the exact dataset column names/order. Do not share or compare sheets before both are submitted.

## Independent annotation procedure

1. The project coordinator assigns real annotator IDs and records them in the tracking file. Do not invent or reuse IDs.
2. Each annotator works independently and fills all seven label columns with `0` or `1`, following the approved guideline version. Leave weather features unchanged.
3. Annotators may add a concise rationale in `comment`. They must not see the other annotator's answers.
4. The coordinator records actual submission timestamps and freezes both original sheets.
5. Merge the original answers into `labels_raw.csv`; never edit or overwrite the submitted originals.
6. Calculate per-label raw agreement and Cohen's kappa before any discussion. Report the number of paired examples and the prevalence of each class. If kappa is undefined because of a constant label, report it as undefined rather than forcing a value.
7. Only after agreement is recorded may annotators discuss disagreements against the guideline. Keep the original two answers unchanged.
8. If consensus is not reached, send the example to a designated third reviewer. Record the real reviewer ID, decision, date and rationale in the adjudication record.
9. Keep unresolved examples excluded from `labels_final.csv` and all training/evaluation splits until adjudicated and reviewed.
10. Only reviewed rows with complete labels, two independent original annotations and the approved guideline version may be merged into the training dataset.

## Disagreement-resolution and third-reviewer procedure

- Preserve each annotator's original label independently.
- First calculate agreement without discussion.
- For each disagreement, ask annotators to cite the relevant guideline clause and source, then attempt a documented consensus.
- If consensus fails, a third reviewer independently reviews the case and records a final decision with rationale.
- If the third reviewer cannot resolve the case, mark it unresolved and exclude it from training.
- Do not rewrite raw labels to match consensus or adjudication.

No annotator identities, submissions, agreement statistics or expert approvals are present in this pilot package.
