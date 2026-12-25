"""Engine deer on the water where the Norwegian build animals lived: swims in 1,000 deer-years, against the tracks (docs/predictions.md 29).

uv run --with numba --with scipy python scripts/norway_engine.py CELL PART PARTS [trips]     prints counts; out/norway/engine_<CELL>[trips]_<PART>.npz"""

import sys

import numba as nb
import numpy as np
from norway_crossings import width
from norway_gaps import PART, build

from wights import RED_DEER, TRIPS, Herd
from wights.standin import Square
from wights.start import founders

_COMPILED_WITH = "cbe11fc69672"  # scripts/compiled_with.py

SIDE, DEER, RES, WEST, NORTH = 20_000, 40, 25, 270_000, 7_115_000


@nb.njit(cache=True)
def across(water, r0, c0, n, f):
    """Shortest way across, m, at the water pixel nearest the middle of each cell of n x n, by the rule the tracks were counted by; at least a pixel."""
    out = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            best, at = np.inf, (-1, -1)
            for a in range(r0 + i * f, r0 + (i + 1) * f):
                for b in range(c0 + j * f, c0 + (j + 1) * f):
                    d = (a + 0.5 - r0 - (i + 0.5) * f) ** 2 + (b + 0.5 - c0 - (j + 0.5) * f) ** 2
                    if water[a, b] and d < best:
                        best, at = d, (a, b)
            if at[0] >= 0:
                out[i, j] = max(width(water, WEST + (at[1] + 0.5) * RES, NORTH - (at[0] + 0.5) * RES), RES)
    return out


if __name__ == "__main__":
    size, part, parts = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    water = np.load("out/norway/water.npz")["water"] > 0
    trips = "trips" if sys.argv[4:] == ["trips"] else ""
    name = trips + ("" if PART == "build" else PART)
    deer_kind = RED_DEER._replace(**TRIPS["middle" if trips else "off"])
    f, n = size // RES, SIDE // size
    deer, _ = build()
    swims, lived, drowned = np.zeros((2, 100), np.int64), np.zeros(2), 0
    for k, (i, (t, e, north, *_)) in enumerate(sorted(deer.items())):
        if k % parts != part:
            continue
        rng = np.random.default_rng(int(i) if str(i).isdigit() else k)
        r0 = int((NORTH - np.median(north)) // RES) - n * f // 2
        c0 = int((np.median(e) - WEST) // RES) - n * f // 2
        if r0 < 0 or c0 < 0 or r0 + n * f > water.shape[0] or c0 + n * f > water.shape[1] or min(r0, c0, water.shape[0] - r0 - n * f, water.shape[1] - c0 - n * f) < 201:
            continue
        share = water[r0:r0 + n * f, c0:c0 + n * f].reshape(n, f, n, f).mean((1, 3))
        sq = Square(SIDE, size, 0)
        sq.land.wet = np.where(share >= 0.25, across(water, r0, c0, n, f), 0.0)
        sq.land.walkable[:] = sq.land.wet == 0
        x, y = e - (WEST + c0 * RES), (NORTH - r0 * RES) - north
        ok = (x > 0) & (y > 0) & (x < SIDE) & (y < SIDE)
        cx, cy = (x[ok] // size).astype(int), (y[ok] // size).astype(int)
        dry = sq.land.walkable[cy, cx]
        if dry.sum() < 100:
            continue
        x, y = x[ok][dry], y[ok][dry]
        herd = Herd(sq.land, sq.standing(5), int(k), 5, deer_kind)
        founders(herd, DEER, int(k))
        at = rng.integers(0, len(x), herd.n)
        herd.a["hx"], herd.a["hy"] = x[at].copy(), y[at].copy()
        herd.a["cell"] = (y[at] // size).astype(np.int64) * n + (x[at] // size).astype(np.int64)
        for _ in range(12):
            alone = herd.a["mother"] < 0  # calves at heel are not counted as swimmers
            lived += np.bincount(herd.a["sex"][alone], minlength=2) / 12
            o = herd.step(sq.food(herd.month, herd.standing))
            drowned += int((o.deaths[:, 2] == 4).sum())
        swims += sq.land.swims
    np.savez(f"out/norway/engine_{size}{name}_{part}.npz", swims=swims, lived=lived, drowned=drowned)
    print(size, trips, part, "deer-years", lived.round(), "drowned", drowned, {lo: (1000 * swims[:, lo // 50:].sum(1) / lived).round() for lo in (50, 200, 500, 1000)})
