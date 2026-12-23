"""Deer beside a river, on four maps: does it hold them, and do paths gather at fords? River depths by month come from wold.

uv run --with-editable wold-rivers scripts/river.py MAP RIVER LIMIT YEARS [SWIM]     seeds 0 to 2, out/river/<MAP>_<RIVER>_<LIMIT>[_<SWIM>]_<SEED>.npz
MAP: open (no river), wall (cannot be crossed), river (depth by month), fords (depth by month, but only shallow in the north half)
RIVER: spey (1011 km2 drained) or middle, riffle depths and speeds of wold in data/river_months.csv
LIMIT: low or high wading limit, both assumed
SWIM: shy or bold, how readily they swim where they cannot wade, both assumed; left out, they never do"""

import sys
from pathlib import Path

import numpy as np
from wold.gates import gait, spread

from wights import Herd
from wights.reluctance import RED_DEER, RED_DEER_LIMITS
from wights.standin import Square
from wights.start import founders

SIDE, CELL, COL = 5000.0, 100.0, 25
# The script's names for the levels of wights.reluctance. A `low` wading limit is the working one, a `high` one the bold animal's.
WADES, SWIMS = {"low": "working", "high": "low"}, {"shy": "working", "bold": "low"}
WADE = RED_DEER["wade"].at()
START = 200  # 8 per km2


def paths(crossing: np.ndarray) -> np.ndarray:
    """Cheapest way between all cells. `crossing`, by row, is what the river cell costs a metre, inf where it is shut."""
    n = round(SIDE / CELL)
    cost, z = np.ones((n, n)), np.zeros((n, n))
    cost[:, COL] = crossing
    none = np.empty(0, np.int64)
    out = np.stack([spread(cost, CELL, i, z, gait(), none)[0] for i in range(n * n)])
    np.fill_diagonal(out, 0)
    return out


def state(river: str, month: int):
    rows = np.genfromtxt("data/river_months.csv", delimiter=",", names=True, dtype=None, encoding="utf-8")
    return rows[(rows["river"] == river) & (rows["month"] == month)][0]


def shallow(river: str, month: int, limit: str) -> bool:
    r = state(river, month)
    d, v = r["depth_m"], r["speed_m_s"]
    return RED_DEER_LIMITS["wade_depth"].allows(d, WADES[limit]) and RED_DEER_LIMITS["wade_push"].allows(d * v, WADES[limit])


def swims(river: str, month: int, how: str) -> bool:
    r = state(river, month)
    return RED_DEER_LIMITS["swim_speed"].allows(r["run_speed_m_s"], SWIMS[how]) and RED_DEER_LIMITS["swim_water"].allows(r["air_c"], SWIMS[how])


def main(kind, river, limit, years, swim=""):
    n = round(SIDE / CELL)
    north = np.arange(n) < n // 2
    shut, wade, free = np.full(n, np.inf), np.full(n, 1 + WADE / CELL), np.ones(n)
    shoal = {"open": free, "wall": shut, "river": wade, "fords": np.where(north, wade, np.inf)}[kind]
    known, months = {}, []
    for m in range(12):
        can = kind in ("open", "wall") or shallow(river, m, limit), bool(swim) and swims(river, m, swim)
        if can not in known:
            across = shoal if can[0] else shut
            known[can] = paths(np.minimum(across, 1 + RED_DEER["swim"].at(SWIMS[swim]) / CELL) if can[1] else across)
        months.append(can)
    print(kind, river, limit, swim, "months waded", sum(a for a, _ in months), "swum", [m + 1 for m, (_, b) in enumerate(months) if b])
    for seed in range(3):
        live(f"{kind}_{river}_{limit}" + (f"_{swim}" if swim else ""), years, seed, [known[c] for c in months], [any(c) for c in months], [b for _, b in months])


def live(name, years, seed, ways, passable, swum):
    n = round(SIDE / CELL)
    sq = Square(SIDE, CELL, seed)
    sq.land.walkable[:, COL] = False  # nobody feeds in the river, on any map, so food is the same on all four
    sq.land.path, sq.land.trips = ways[0], np.zeros((n * n, n * n), np.int64)
    herd = Herd(sq.land, sq.standing(5), seed, 5)
    founders(herd, START, seed)
    x = np.arange(n * n) % n
    herd.a["hx"] = herd.a["hx"] % ((COL - 1) * CELL)  # all begin on the west bank
    herd.a["cell"] = (herd.a["hy"] // CELL).astype(int) * n + (herd.a["hx"] // CELL).astype(int)
    out = dict(days=[], eaten=[], stock=[], crossings=[], alive=[], can=[])
    over = np.zeros((2, n * n, n * n), np.int64)  # in months without swimming, and with
    for _ in range(12 * years):
        m = herd.month % 12
        can, sq.land.path = passable[m], ways[m]
        before = sq.land.trips.copy()
        o = herd.step(sq.food(herd.month, herd.standing))
        made = sq.land.trips - before
        cross = made * ((x[:, None] < COL) != (x < COL))
        over[int(swum[m])] += cross
        bank = lambda v: np.array([v[:, :COL].sum(), v[:, COL + 1:].sum()])  # noqa: E731
        for k, v in dict(days=bank(o.presence), eaten=bank(o.eaten.sum(-1)), stock=bank(herd.standing.sum(-1)), crossings=cross.sum(), alive=herd.n, can=can).items():
            out[k].append(v)
    s, a, b = np.nonzero(over)
    Path("out/river").mkdir(parents=True, exist_ok=True)
    np.savez_compressed(f"out/river/{name}_{seed}.npz", start=herd.month - 12 * years, **{k: np.array(v) for k, v in out.items()}, swam=s.astype(bool), a=a, b=b, trips=over[s, a, b])


if __name__ == "__main__":
    main(*sys.argv[1:4], int(sys.argv[4]), *sys.argv[5:])
