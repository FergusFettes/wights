"""Deer beside a river, on four maps: does it hold them, and do paths gather at fords? River depths by month come from wold.

uv run --with wold-rivers scripts/river.py MAP LIMIT SEED YEARS     writes out/river/<MAP>_<LIMIT>_<SEED>.npz
MAP: open (no river), wall (cannot be crossed), river (depth by month), fords (depth by month, but only shallow in the north half)
LIMIT: low or high wading limit, both assumed"""

import sys
from pathlib import Path

import numpy as np
from wold.gates import spread

from wights import Herd
from wights.standin import Square
from wights.start import founders

SIDE, CELL, COL = 5000.0, 100.0, 25
WADE = 100.0  # metres of walking one wade is worth. Assumed
LIMITS = {"low": (0.5, 0.5), "high": (1.2, 1.5)}  # depth m, and depth times speed m2/s. Assumed: none measured for deer
START = 200  # 8 per km2


def paths(crossing: np.ndarray) -> np.ndarray:
    """Cheapest way between all cells. `crossing`, by row, is what the river cell costs a metre, inf where it is shut."""
    n = round(SIDE / CELL)
    cost, z = np.ones((n, n)), np.zeros((n, n))
    cost[:, COL] = crossing
    none = np.empty(0, np.int64)
    out = np.stack([spread(cost, CELL, i, z, 0.0, none)[0] for i in range(n * n)])
    np.fill_diagonal(out, 0)
    return out


def shallow(month: int, limit: str) -> bool:
    d, v = np.loadtxt("data/river_months.csv", delimiter=",", skiprows=1, usecols=(1, 2))[month]
    deep, push = LIMITS[limit]
    return d <= deep and d * v <= push


def main(kind, limit, seed, years):
    n = round(SIDE / CELL)
    sq = Square(SIDE, CELL, seed)
    sq.land.walkable[:, COL] = False  # nobody feeds in the river, on any map, so food is the same on all four
    north = np.arange(n) < n // 2
    shut, wade, free = np.full(n, np.inf), np.full(n, 1 + WADE / CELL), np.ones(n)
    ways = {"shut": paths(shut), "open": paths({"open": free, "wall": shut, "river": wade, "fords": np.where(north, wade, np.inf)}[kind])}
    sq.land.path, sq.land.trips = ways["open"], np.zeros((n * n, n * n), np.int64)
    herd = Herd(sq.land, sq.standing(5), seed, 5)
    founders(herd, START, seed)
    x = np.arange(n * n) % n
    herd.a["hx"] = herd.a["hx"] % ((COL - 1) * CELL)  # all begin on the west bank
    herd.a["cell"] = (herd.a["hy"] // CELL).astype(int) * n + (herd.a["hx"] // CELL).astype(int)
    out = dict(days=[], eaten=[], stock=[], crossings=[], alive=[], can=[])
    over = np.zeros((n * n, n * n), np.int64)
    for _ in range(12 * years):
        m = herd.month % 12
        can = kind in ("open", "wall") or shallow(m, limit)
        sq.land.path = ways["open"] if can else ways["shut"]
        before = sq.land.trips.copy()
        o = herd.step(sq.food(herd.month, herd.standing))
        made = sq.land.trips - before
        cross = made * ((x[:, None] < COL) != (x < COL))
        over += cross
        bank = lambda v: np.array([v[:, :COL].sum(), v[:, COL + 1:].sum()])  # noqa: E731
        for k, v in dict(days=bank(o.presence), eaten=bank(o.eaten.sum(-1)), stock=bank(herd.standing.sum(-1)), crossings=cross.sum(), alive=herd.n, can=can).items():
            out[k].append(v)
    a, b = np.nonzero(over)
    Path("out/river").mkdir(parents=True, exist_ok=True)
    np.savez_compressed(f"out/river/{kind}_{limit}_{seed}.npz", start=herd.month - 12 * years, **{k: np.array(v) for k, v in out.items()}, a=a, b=b, trips=over[a, b])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
