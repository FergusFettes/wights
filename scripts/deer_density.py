"""Red deer per km2 from the build half of NatureScot's counts, by square of 5 km, shut squares cut out first (docs/predictions.md 140). Reads data/raw/deercount/building.csv alone.
A square with no deer in a count may be empty or may be in the kept half; the two look alike here, so only squares with deer are told, which leans high.
uv run --with scipy python scripts/deer_density.py                        out/deer-density.csv and what is in it
uv run --with scipy python scripts/deer_density.py box WEST SOUTH EAST NORTH    in metres, one box, season by season"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull, Delaunay
from shut_squares import squares

OPEN, SIDE, INSIDE, STEP = Path("data/raw/deercount/building.csv"), 5000, 0.9, 250  # m; share of a square inside the ground its count spans; m between points asked


def counts():
    """{(count, season, area): rows of x, y, deer}, only on open squares; and the squares of each."""
    shut, got = squares(deer=True), defaultdict(list)
    for r in csv.DictReader(open(OPEN)):
        x, y = int(r["x"]), int(r["y"])
        if (x // 10_000, y // 10_000) in shut or r["area"].strip().upper().startswith(("ARRAN", "RUM", "GLENFESHIE")):
            continue
        got[r["count"], int(r["season"]), r["area"].strip()].append((x, y, float(r["total"] or 0), int(r["type"])))
    return {k: np.array(v) for k, v in got.items()}


def rows():
    """count, season, area, west, south, deer per km2 of the square, share of the square spanned, deer counted."""
    out = []
    for (c, season, area), v in counts().items():
        if len(np.unique(v[:, :2], axis=0)) < 4:
            continue
        try:
            span = Delaunay(v[ConvexHull(v[:, :2]).vertices, :2])
        except Exception:  # all in one line
            continue
        for sx, sy in {(int(x // SIDE), int(y // SIDE)) for x, y in v[:, :2]}:
            p = np.stack(np.meshgrid(np.arange(sx * SIDE + STEP / 2, (sx + 1) * SIDE, STEP), np.arange(sy * SIDE + STEP / 2, (sy + 1) * SIDE, STEP)), -1).reshape(-1, 2)
            inside = float((span.find_simplex(p) >= 0).mean())
            here = (v[:, 0] // SIDE == sx) & (v[:, 1] // SIDE == sy)
            out.append((c, season, area, sx * SIDE, sy * SIDE, v[here, 2].sum() / (SIDE / 1000) ** 2, inside, v[here, 2].sum()))
    return out


def box(w, s, e, n):
    """By count: the squares it spans that touch the box, weighed by how much of them is in it."""
    by = defaultdict(list)
    for c, season, area, x, y, d, inside, _ in rows():
        a = max(min(e, x + SIDE) - max(w, x), 0) * max(min(n, y + SIDE) - max(s, y), 0) / 1e6
        if a > 0 and inside >= INSIDE:
            by[season, area, c].append((a, d))
    for k, v in sorted(by.items()):
        a, d = np.array(v).T
        print(f"{k[0]} {k[1]}: {(a * d).sum() / a.sum():.1f} deer per km2 of ground, water in it, over {a.sum():.0f} km2 of the box, {len(v)} squares {d.min():.1f} to {d.max():.1f}")


def table():
    r = [v for v in rows() if v[6] >= INSIDE]
    with open("out/deer-density.csv", "w", newline="") as f:
        csv.writer(f).writerows(["count season area west south deer_km2 inside deer".split(), *r])
    sq = defaultdict(list)
    for v in r:
        sq[v[3], v[4]].append(v[5])
    d = np.array([np.mean(v) for v in sq.values()])
    print(f"{len(r)} counted squares, {len(sq)} places of 5 km, {len({(x // 10_000, y // 10_000) for x, y in sq})} of 10 km; deer per km2, mean over a place's seasons: " + ", ".join(f"{q} % {np.percentile(d, q):.1f}" for q in (5, 25, 50, 75, 95)) + f", mean {d.mean():.1f}")


if __name__ == "__main__":
    box(*map(float, sys.argv[2:])) if len(sys.argv) > 2 else table()
