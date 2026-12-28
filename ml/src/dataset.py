"""Load and check the labelled dataset written by climora_data.merge_labels."""
import hashlib
from datetime import date

from climora_data.common import FEATURES, LABELS, read_csv

from .schema import InvalidInput, validate


class DatasetError(ValueError):
    pass


def load(path, allow_synthetic=False):
    if not path.exists():
        raise DatasetError(f"No dataset at {path}. Collect, label and merge first (see README).")
    rows = read_csv(path)
    if not rows:
        raise DatasetError("The dataset is empty.")
    zones = sorted({r.get("climate_zone", "") for r in rows} - {""})
    errors, ids, days, synthetic = [], set(), set(), False
    for r in rows:
        row_id = r.get("row_id", "")
        try:
            validate(r, zones)
            date.fromisoformat(r.get("date", ""))
        except (InvalidInput, ValueError) as error:
            errors.append(f"{row_id}: {error}")
            continue
        if int(float(r["month"])) != date.fromisoformat(r["date"]).month:
            errors.append(f"{row_id}: month does not match date")
        if not row_id or row_id in ids:
            errors.append(f"{row_id}: empty or duplicate row_id")
        key = (r.get("location_id"), r["date"])
        if not key[0] or key in days:
            errors.append(f"{row_id}: empty location_id or duplicate location-day")
        ids.add(row_id)
        days.add(key)
        if any(r.get(label) not in ("0", "1") for label in LABELS):
            errors.append(f"{row_id}: labels must all be 0 or 1")
        if r.get("review_status") != "reviewed":
            errors.append(f"{row_id}: not reviewed")
        if len(set(r.get("annotator_ids", "").split(";")) - {""}) != 2:
            errors.append(f"{row_id}: needs two annotator IDs")
        if r.get("data_source", "").startswith("synthetic"):
            synthetic = True
        elif not r.get("data_source", "").startswith("open-meteo:"):
            errors.append(f"{row_id}: unknown data_source")
    if len({r.get("guideline_version") for r in rows}) != 1:
        errors.append("rows mix guideline versions")
    if errors:
        raise DatasetError("Dataset rejected:\n" + "\n".join(errors[:30]))
    if synthetic and not allow_synthetic:
        raise DatasetError("Dataset contains synthetic rows. They are for software tests only.")
    for r in rows:
        for name in FEATURES:
            if name != "climate_zone":
                r[name] = float(r[name])
    info = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "rows": len(rows),
            "synthetic": synthetic, "guideline_version": rows[0]["guideline_version"],
            "data_kinds": sorted({r.get("data_kind", "") for r in rows})}
    return rows, info
