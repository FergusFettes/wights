"""Engine deer on the water where the Norwegian build animals lived: swims in 1,000 deer-years, against the tracks (docs/predictions.md 29).

uv run --with scipy python scripts/norway_engine.py CELL PART PARTS     prints counts; out/norway/engine_<CELL>_<PART>.npz"""

import sys

import numpy as np
from norway_gaps import build

from wights import Herd
from wights.standin import Square
from wights.start import founders

SIDE, DEER, RES, WEST, NORTH = 12_000, 40, 25, 270_000, 7_115_000

if __name__ == "__main__":
    size, part, parts = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    water = np.load("out/norway/water.npz")["water"] > 0
    f, n = size // RES, SIDE // size
    deer, _ = build()
    swims, lived, drowned = np.zeros((2, 100), np.int64), np.zeros(2), 0
    for k, (i, (t, e, north, *_)) in enumerate(sorted(deer.items())):
        if k % parts != part:
            continue
        rng = np.random.default_rng(int(i) if str(i).isdigit() else k)
        r0 = int((NORTH - np.median(north)) // RES) - n * f // 2
        c0 = int((np.median(e) - WEST) // RES) - n * f // 2
        if r0 < 0 or c0 < 0 or r0 + n * f > water.shape[0] or c0 + n * f > water.shape[1]:
            continue
        share = water[r0:r0 + n * f, c0:c0 + n * f].reshape(n, f, n, f).mean((1, 3))
        sq = Square(SIDE, size, 0)
        sq.land.wet = np.where(share >= 0.25, share * size, 0.0)  # all of a cell from three quarters on
        sq.land.wet[share >= 0.75] = size
        sq.land.walkable[:] = sq.land.wet == 0
        x, y = e - (WEST + c0 * RES), (NORTH - r0 * RES) - north
        ok = (x > 0) & (y > 0) & (x < SIDE) & (y < SIDE)
        cx, cy = (x[ok] // size).astype(int), (y[ok] // size).astype(int)
        dry = sq.land.walkable[cy, cx]
        if dry.sum() < 100:
            continue
        x, y = x[ok][dry], y[ok][dry]
        herd = Herd(sq.land, sq.standing(5), int(k), 5)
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
    np.savez(f"out/norway/engine_{size}_{part}.npz", swims=swims, lived=lived, drowned=drowned)
    print(size, part, "deer-years", lived.round(), "drowned", drowned, {lo: (1000 * swims[:, lo // 50:].sum(1) / lived).round() for lo in (50, 200, 500, 1000)})
