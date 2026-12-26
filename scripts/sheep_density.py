"""Ewes and all sheep per km2 of each test place, from the June census of 2023 by parish, stepped back to the years before the wood survey (docs/predictions.md 142).
uv run --with openpyxl --with shapely python scripts/sheep_density.py      out/real/sheep.json
Scottish Government, June Agricultural Census 2023, ad hoc tables, and the map of agricultural parishes: Open Government Licence v3."""

import json
from pathlib import Path

import numpy as np
import openpyxl
from shapely import box, make_valid
from shapely.geometry import shape

HOME = Path(__file__).parents[1]
RAW = HOME / "data/raw/sheep-parish"
# Sheep then over sheep in 2023, the mean of 1998 to 2012: the young trees counted in 2006 to 2012 stood under these. Scotland whole, and two Lochaber parishes, the only Highland ones with every year told
YEARS = range(1998, 2013)


def table(book, sheet):
    return list(openpyxl.load_workbook(RAW / book, data_only=True)[sheet].iter_rows(values_only=True))


def back():
    out = []
    for sheet, k in (("Table_4", 2), ("Table_3", 4)):
        by = {r[0]: r[k] for r in table("lochaber-and-scotland-1982-2024.xlsx", sheet) if isinstance(r[0], int)}
        out.append(float(np.mean([by[y] for y in YEARS]) / by[2023]))
    return out


def main():
    count = {r[2]: (r[6], r[7]) for r in table("ewes-by-parish-2023.xlsx", "Table_1") if isinstance(r[2], int)}
    told = [(e, s) for e, s in count.values() if isinstance(e, int) and isinstance(s, int) and s]
    share = sum(e for e, _ in told) / sum(s for _, s in told)
    parishes = [(p["properties"]["parish"], make_valid(shape(p["geometry"]))) for p in json.loads((RAW / "parishes.json").read_text())]
    low, high = back()
    out = {}
    for name in json.loads((HOME / "out/real/places.json").read_text()):
        x, y = int(name[1:4]) * 1000, int(name[5:]) * 1000
        square, known, land, ewes, sheep = box(x, y, x + 10_000, y + 10_000), 0.0, 0.0, 0.0, 0.0
        for code, form in parishes:
            if not form.intersects(square):
                continue
            part = form.intersection(square).area / 1e6
            land += part
            e, s = count.get(code, ("c", "c"))
            if not isinstance(e, int) and isinstance(s, int):
                e = s * share
            if not isinstance(e, int | float):
                continue
            known += part
            ewes += e / (form.area / 1e6) * part
            sheep += (s if isinstance(s, int) else e / share) / (form.area / 1e6) * part
        out[name] = dict(ewes=ewes / known, sheep=sheep / known, known=known / land) if known else dict(known=0.0)
    (HOME / "out/real/sheep.json").write_text(json.dumps(dict(ewe_share=share, back=dict(scotland=low, lochaber=high), places=out), indent=1))
    e = np.array([v["ewes"] for v in out.values() if v["known"] >= 0.5])
    print(f"ewes are {share:.2f} of sheep in June; 1998 to 2012 over 2023: Scotland {low:.2f}, Lochaber {high:.2f}")
    print(f"{len(e)} of {len(out)} places with half their land told; ewes per km2 in 2023: least {e.min():.1f}, quartiles {np.percentile(e, [25, 50, 75]).round(1)}, most {e.max():.1f}")


if __name__ == "__main__":
    main()
