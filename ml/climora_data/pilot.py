"""Draw the pilot labelling sheet, spread across months and locations."""
import random
from collections import Counter

from .common import FEATURES, ML, SHEET_COLUMNS, load_config, read_csv, write_csv


def select(rows, size, seed):
    pool = list(rows)
    random.Random(seed).shuffle(pool)
    months, places, pairs, chosen = Counter(), Counter(), Counter(), []
    while pool and len(chosen) < size:
        row = min(pool, key=lambda r: (months[r["month"]], places[r["location_id"]],
                                       pairs[r["month"], r["location_id"]]))
        pool.remove(row)
        chosen.append(row)
        months[row["month"]] += 1
        places[row["location_id"]] += 1
        pairs[row["month"], row["location_id"]] += 1
    return sorted(chosen, key=lambda r: r["row_id"])


def make_sheet(root=ML):
    config = load_config(root)
    path = root / "data/interim/labelling_sheet.csv"
    if path.exists():
        raise SystemExit(f"{path} already exists; not overwriting it.")
    rows = read_csv(root / "data/interim/weather_daily.csv")
    complete = [r for r in rows if all(r[c] != "" for c in FEATURES)]
    chosen = select(complete, config["pilot_rows"], config["pilot_seed"])
    write_csv(path, SHEET_COLUMNS, [{c: r.get(c, "") for c in SHEET_COLUMNS} for r in chosen])
    print(f"{len(chosen)} rows written; {len(rows) - len(complete)} rows with blank features were not eligible.")
    return chosen


if __name__ == "__main__":
    make_sheet()
