"""Write the quality, label-distribution and coverage reports from the files on disk.

    python -m climora_data.report
"""
import hashlib
import statistics
from collections import Counter
from datetime import date

from . import features
from .annotation import approved_version, paths, refresh
from .build_from_probe import EXPECTED_HEADER
from .common import LABELS, ML, read_csv
from .full import NUMERIC, km, locations

TARGET = 5000
NORTH = 10.0  # latitude used here only to describe coverage


def season(month):
    """Coarse description only; onset differs across Nigeria."""
    return "Apr-Oct (mostly wet)" if 4 <= month <= 10 else "Nov-Mar (mostly dry)"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    return "\n".join(out + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows])


def checks(rows, provenance, root):
    """Every count is a number of failing rows."""
    bounds = {"temp_min_c": (-60, 60), "temp_max_c": (-60, 60), "feels_like_max_c": (-60, 80),
              "humidity_avg_pct": (0, 100), "humidity_max_pct": (0, 100), "uv_max": (0, 20),
              "rain_total_mm": (0, 7200), "rain_max_hourly_mm": (0, 300),
              "rain_prob_max_pct": (0, 100), "wind_max_kmh": (0, 300), "gust_max_kmh": (0, 300)}
    source = {p["row_id"]: p for p in provenance}
    hashes = {}
    for p in provenance:
        name = p["response_file"]
        if name not in hashes:
            hashes[name] = hashlib.sha256((root / name).read_bytes()).hexdigest()
    keys = Counter((r["location_id"], r["date"]) for r in rows)
    vectors = Counter((r["date"], *(r[c] for c in NUMERIC)) for r in rows)
    repeats = Counter((r["location_id"], *(r[c] for c in NUMERIC)) for r in rows)
    return {
        "missing required weather or metadata value": sum(
            any(r[c] == "" for c in [*NUMERIC, "climate_zone", "month", "data_source", "data_kind"])
            for r in rows),
        "value out of range": sum(any(not bounds[c][0] <= float(r[c]) <= bounds[c][1]
                                      for c in NUMERIC) for r in rows),
        "minimum temperature above maximum": sum(
            float(r["temp_min_c"]) > float(r["temp_max_c"]) for r in rows),
        "average humidity above maximum": sum(
            float(r["humidity_avg_pct"]) > float(r["humidity_max_pct"]) for r in rows),
        "hourly rain above daily total": sum(
            float(r["rain_max_hourly_mm"]) > float(r["rain_total_mm"]) + 1e-6 for r in rows),
        "month disagrees with date": sum(
            int(r["month"]) != date.fromisoformat(r["date"]).month for r in rows),
        "duplicate location-day": sum(n - 1 for n in keys.values()),
        "identical weather at two locations on one date": sum(n - 1 for n in vectors.values()),
        "identical weather repeated at one location": sum(n - 1 for n in repeats.values()),
        "no provenance record": sum(r["row_id"] not in source for r in rows),
        "response file hash mismatch": sum(
            hashes[p["response_file"]] != p["response_sha256"] for p in provenance),
    }


def label_report(rows):
    out = ["# Label distribution and class balance", "",
           f"Rows with reviewed labels: **{len(rows)}**.", ""]
    if not rows:
        return "\n".join(out + [
            "No reviewed labels exist, so prevalence, co-occurrence, rare combinations and "
            "geographic or seasonal label patterns cannot be measured. This report fills itself "
            "in after `annotation finalize`.", ""])
    n = len(rows)
    out += [table(["Label", "Positive", "Negative", "Prevalence"],
                  [[c, (k := sum(r[c] == "1" for r in rows)), n - k, f"{k / n:.1%}"]
                   for c in LABELS]), "", "## Co-occurrence (rows positive for both)", "",
            table(["", *LABELS], [[a, *(sum(r[a] == r[b] == "1" for r in rows) for b in LABELS)]
                                  for a in LABELS]), "", "## Label combinations", ""]
    combos = Counter("+".join(c for c in LABELS if r[c] == "1") or "(none)" for r in rows)
    out += [f"{len(combos)} distinct combinations; {sum(v < 10 for v in combos.values())} occur "
            "fewer than 10 times.", "",
            table(["Combination", "Rows"], combos.most_common()), ""]
    for title, key in [("location", lambda r: r["location_id"]),
                       ("climate zone", lambda r: r["climate_zone"]),
                       ("season", lambda r: season(int(r["month"])))]:
        groups = sorted({key(r) for r in rows})
        out += [f"## Prevalence by {title}", "", table(
            ["Label", *groups],
            [[c, *(f"{statistics.mean(r[c] == '1' for r in rows if key(r) == g):.0%}"
                   for g in groups)] for c in LABELS]), ""]
    out += ["## Median conditions when each label is 0 / 1", ""]
    body, warnings = [], []
    for label in LABELS:
        cells = [label]
        for feature in NUMERIC:
            low = [float(r[feature]) for r in rows if r[label] == "0"]
            high = [float(r[feature]) for r in rows if r[label] == "1"]
            if low and high:
                cells.append(f"{statistics.median(low):g} / {statistics.median(high):g}")
                if n >= 200 and (max(low) < min(high) or max(high) < min(low)):
                    warnings.append(f"`{label}` is perfectly separated by `{feature}`: "
                                    "check that it was not assigned by a cut-off.")
            else:
                cells.append("one class")
        body.append(cells)
    out += [table(["Label", *NUMERIC], body), "", "## Threshold-copy warnings", "",
            "\n".join(warnings) or "None.", ""]
    return "\n".join(out)


def coverage_report(rows, places):
    ids = sorted({r["location_id"] for r in rows})
    out = ["# Geographic and seasonal coverage (weather examples, labelled or not)", "",
           f"Examples: {len(rows)}. Locations with data: {len(ids)}. "
           f"Dates: {min(r['date'] for r in rows)} to {max(r['date'] for r in rows)}.", "",
           f"**Locations north of {NORTH:g} degrees N with data: "
           f"{sum(float(places[i]['latitude']) > NORTH for i in ids)}.**", "",
           table(["Location", "Latitude", "Longitude", "Zone", "Rows", "Nearest other (km)"],
                 [[i, places[i]["latitude"], places[i]["longitude"], places[i]["climate_zone"],
                   sum(r["location_id"] == i for r in rows),
                   round(min(km(places[i], places[j]) for j in ids if j != i)) if len(ids) > 1 else "-"]
                  for i in ids]), ""]
    for title, key in [("Year", lambda r: r["date"][:4]), ("Month", lambda r: int(r["month"])),
                       ("Season", lambda r: season(int(r["month"]))),
                       ("Climate zone", lambda r: r["climate_zone"])]:
        counts = Counter(key(r) for r in rows)
        out += [f"## {title}", "", table([title, "Rows"], sorted(counts.items())), ""]
    out += ["## Feature spread", "", table(
        ["Feature", "Min", "5th pct", "Median", "95th pct", "Max"],
        [[c, f"{v[0]:g}", f"{v[len(v) // 20]:g}", f"{statistics.median(v):g}",
          f"{v[len(v) * 19 // 20]:g}", f"{v[-1]:g}"]
         for c in NUMERIC for v in [sorted(float(r[c]) for r in rows)]]), ""]
    missing = sorted(set(places) - set(ids))
    out += [f"## Candidate locations with no data yet ({len(missing)})", "",
            table(["Location", "Latitude", "Longitude", "Zone"],
                  [[i, places[i]["latitude"], places[i]["longitude"], places[i]["climate_zone"]]
                   for i in missing]), ""]
    return "\n".join(out)


def build(root=ML):
    p = paths(root)
    refresh(root)
    examples = read_csv(p["examples"])
    provenance = read_csv(root / "data/interim/weather_provenance.csv")
    final = read_csv(p["dataset"]) if p["dataset"].is_file() else []
    splits = read_csv(root / "data/interim/split_metadata.csv")
    exclusions = read_csv(root / "data/interim/exclusions.csv")
    results = checks(examples, provenance, root)
    complete = sum(all(r[c] != "" for c in EXPECTED_HEADER
                       if c not in ("comment",)) and all(r[c] in ("0", "1") for c in LABELS)
                   for r in final)
    gates = [
        ("At least 5,000 complete reviewed examples", complete >= TARGET, f"{complete}"),
        ("Guideline approved (OD-27)", approved_version(p) is not None,
         approved_version(p) or "not approved"),
        ("Weather checks on all examples", not any(results.values()),
         f"{sum(results.values())} failures"),
        ("Northern locations covered", any(float(locations(root)[r['location_id']]['latitude']) > NORTH
                                           for r in examples), "see coverage report"),
    ]
    out = ["# Dataset quality report", "",
           f"**Status: {'PASSES automated gates' if all(g[1] for g in gates) else 'NOT COMPLETE. Do not train.'}**",
           "", table(["Gate", "Result", "Detail"],
                     [[g, "PASS" if ok else "FAIL", d] for g, ok, d in gates]), "",
           "## Counts", "",
           table(["Dataset", "Rows"], [
               ["Weather examples awaiting annotation (data/interim/weather_examples.csv)", len(examples)],
               ["Final reviewed examples (data/processed/dataset.csv)", len(final)],
               ["Excluded location-days (data/interim/exclusions.csv)", len(exclusions)]]), "",
           "## Exclusion reasons", "",
           table(["Reason", "Days"], Counter(e["reason"] for e in exclusions).most_common()), "",
           "## Automated checks on weather examples", "",
           table(["Check", "Failing rows"], results.items()), "",
           "Labels are blank in weather examples by design.", "",
           "## Proposed splits (OD-28 open)", "",
           table(["Split", "Rows"], Counter(s["time_split"] for s in splits).most_common()), "",
           table(["Location cluster (within 100 km)", "Rows"],
                 sorted(Counter(s["location_cluster"] for s in splits).items())), "",
           f"Consecutive days are correlated, so {len(examples):,} rows carry less information than that many "
           "independent cases. Never split these rows at random.", "",
           "## What these data are", "",
           "Modelled Historical Forecast output (stitched series), not station observations or "
           "reanalysis. No forecast issue time or lead time is exposed, so forecast-time skill "
           "cannot be tested with these rows.", ""]
    processed = p["dataset"].parent
    (processed / "dataset_quality_report.md").write_text("\n".join(out), encoding="utf-8")
    (processed / "label_distribution_report.md").write_text(label_report(final), encoding="utf-8")
    (processed / "coverage_report.md").write_text(coverage_report(examples, locations(root)),
                                                  encoding="utf-8")
    return results, gates


if __name__ == "__main__":
    results, gates = build()
    print(results)
    for gate in gates:
        print(gate)
