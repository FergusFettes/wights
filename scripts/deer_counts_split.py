"""Splits NatureScot's deer counts (points, 2000 on) into a part to build on and a part kept as a test, printing no count of deer.
Kept: all from season CUT on, and in every 5 km square counted in two seasons or more its latest season. scripts/deer_counts_split.py [CUT]     without CUT: how many counts and squares each season has"""

import csv
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

RAW, KEPT = Path("data/raw/deercount"), Path("data/raw/deercount-kept-do-not-open")  # the packages as fetched lie with the kept part
index = {int(r["COUNT_ID"]): r for r in csv.DictReader(open(KEPT / "count_index.csv", encoding="utf-8-sig", errors="replace"))}
db = sqlite3.connect(KEPT / "dcp.gpkg")
db.row_factory = sqlite3.Row


def place(blob):
    """National grid metres from a GeoPackage point."""
    import struct

    skip = 8 + {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(blob[3] >> 1) & 7]
    return struct.unpack(("<" if blob[skip] else ">") + "2d", blob[skip + 5 : skip + 21])


rows, odd = [], 0
for r in db.execute("select * from DCP_SCOTLAND"):
    if r["COUNT_ID"] not in index:
        odd += 1
        continue
    if (r["SPECIES"] or "RED").upper() not in ("RED", "0"):
        continue
    x, y = place(r["geom"])
    i = index[r["COUNT_ID"]]
    rows.append((int(i["YEAR"][:4]), r["COUNT_ID"], i["AREA_NAME"], i["START_DATE"][:10], i["COUNT_TYPE_ID"], round(x), round(y), r["STAGS"], r["HINDS"], r["CALVES"], r["UNCL"], r["TOTAL"]))
square = lambda r: (r[5] // 5000, r[6] // 5000)  # noqa: E731
seen = defaultdict(set)
for r in rows:
    seen[square(r)].add(r[0])
print(len(rows), "groups of red deer;", odd, "without a dated count;", len(seen), "squares of 5 km,", sum(len(v) > 1 for v in seen.values()), "in two seasons or more")
if len(sys.argv) < 2:
    for y in sorted({r[0] for r in rows}):
        q = [r for r in rows if r[0] == y]
        print(f"{y}-{y + 1}: counts {len({r[1] for r in q}):3d}, squares {len({square(r) for r in q}):4d}, of them counted before too {sum(min(seen[s]) < y for s in {square(r) for r in q}):4d}")
else:
    cut = int(sys.argv[1])
    kept = lambda r: r[0] >= cut or (len(seen[square(r)]) > 1 and r[0] == max(seen[square(r)]))  # noqa: E731
    KEPT.mkdir(exist_ok=True)
    head = "season count area start type x y stags hinds calves unclassified total".split()
    for path, part in ((RAW / "building.csv", [r for r in rows if not kept(r)]), (KEPT / "kept.csv", [r for r in rows if kept(r)])):
        with open(path, "w", newline="") as f:
            csv.writer(f).writerows([head, *part])
        print(path, len(part), "groups,", len({square(r) for r in part}), "squares")
