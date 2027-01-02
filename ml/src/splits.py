"""Split by date blocks, with a gap between blocks, plus held-out locations.

Every location on one date falls in the same block, so neighbouring places cannot
put one weather event on both sides. The gap covers events lasting several days.
"""
from datetime import date, timedelta


def split(rows, config):
    cfg = config["split"]
    dates = sorted({date.fromisoformat(r["date"]) for r in rows})
    val_start, test_start = cfg.get("val_start"), cfg.get("test_start")
    if bool(val_start) != bool(test_start):
        raise ValueError("Set both val_start and test_start, or neither.")
    if val_start:
        val_start, test_start = date.fromisoformat(val_start), date.fromisoformat(test_start)
    else:
        if len(dates) < 10:
            raise ValueError("Too few distinct dates to split.")
        val_start, test_start = dates[int(len(dates) * 0.6)], dates[int(len(dates) * 0.8)]
    gap = timedelta(days=cfg["gap_days"])
    if not val_start + gap < test_start:
        raise ValueError("val_start plus the gap must be before test_start.")
    held = set(cfg.get("holdout_locations") or [])
    unknown = held - {r["location_id"] for r in rows}
    if unknown:
        raise ValueError(f"Unknown holdout locations: {sorted(unknown)}")
    parts = {"train": [], "val": [], "test": [], "dropped": []}
    for r in rows:
        day = date.fromisoformat(r["date"])
        if day >= test_start:
            name = "test"
        elif r["location_id"] in held:
            name = "dropped"  # held-out places are only ever seen in test
        elif day < val_start - gap:
            name = "train"
        elif val_start <= day < test_start - gap:
            name = "val"
        else:
            name = "dropped"
        parts[name].append(r)
    for name in ("train", "val", "test"):
        if not parts[name]:
            raise ValueError(f"The {name} split is empty.")
    info = {"val_start": str(val_start), "test_start": str(test_start), "gap_days": cfg["gap_days"],
            "holdout_locations": sorted(held), **{f"{k}_rows": len(v) for k, v in parts.items()},
            "test_row_ids": sorted(r["row_id"] for r in parts["test"])}
    return parts, info
