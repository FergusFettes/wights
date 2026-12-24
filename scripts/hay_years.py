"""How far a year's grass strays from the usual, plots without manure on Park Grass (Rothamsted, CC BY 4.0; docs/predictions.md 72). uv run --with openpyxl python scripts/hay_years.py"""

import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
import openpyxl

RAW = Path(__file__).parents[1] / "data/raw/parkgrass"


def number(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return np.nan


def rows():
    with open(RAW / "y2/01-OAyieldsperiod2/crop_data.csv", encoding="utf-8-sig") as f:
        yield from csv.DictReader(f)
    s = openpyxl.load_workbook(RAW / "y3.xlsx", read_only=True, data_only=True)["crop_data"].iter_rows(values_only=True)
    head = next(s)
    yield from (dict(zip(head, r, strict=False)) for r in s)


if __name__ == "__main__":
    got = defaultdict(dict)
    for r in rows():
        if str(r["treatments"]).strip().lower() == "nil":
            cut = [number(r.get(k)) for k in ("yield_dry_matter_cut_1", "yield_dry_matter_cut_2")]
            got[str(r["plot_id"])][int(number(r["harvest_year"]))] = cut
    print("| plot | years | mean t/ha | spread of ln yield, first cut | both cuts | years of both under 0.8, 0.7, 0.6 of the usual |\n|" + "---|" * 6)
    for k, v in sorted(got.items()):
        y = np.array(sorted(v))
        c = np.array([v[i] for i in y])
        ok = np.isfinite(c[:, 0])
        if ok.sum() < 30:
            continue
        y, one, both = y[ok], c[ok, 0], np.nansum(c[ok], 1)
        off = []
        for z in (one, both):
            z = np.log(np.maximum(z, 0.01))
            off.append(z - [np.median(z[np.abs(y - i) <= 7]) for i in y])  # against the middle of the fifteen years about it
        sd = [np.std(o) for o in off]
        print(f"| {k} | {y[0]} to {y[-1]}, {len(y)} | {both.mean():.1f} | {sd[0]:.2f} | {sd[1]:.2f} | {', '.join(f'{(np.exp(off[1]) < q).mean():.2f}' for q in (0.8, 0.7, 0.6))} |")
