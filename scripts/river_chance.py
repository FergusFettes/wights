"""Who first reaches the far bank of a river that deer rarely cross, and when a first breeding group is there (docs/predictions.md 35).

uv run python scripts/river_chance.py CASE YEARS SEED...     out/chance/<CASE>_<SEED>.npz
CASE: spey-low, spey-working, spey-high: the Spey at 1,011 km2 by month; or a number: the same chance a look, all year, for any deer
uv run python scripts/river_chance.py tell"""

import sys
from pathlib import Path

import numpy as np

from wights import Herd
from wights.reluctance import FAST, WATER
from wights.standin import Square
from wights.start import founders

SIDE, CELL, COL, START = 5000.0, 100.0, 25, 200
GROUP = 3  # hinds living on the far bank, in a year with a calf born there


def waters(case):
    """The river's width, m, and each month's Water."""
    level = case.removeprefix("spey-")
    if level == case:
        flat = WATER._replace(at_200=float(case), fall=0.0, stags=1.0, months=(1.0,) * 12, drowned=0.0, round_m=0.0)
        return 40.0, [flat] * 12
    t = np.genfromtxt("data/river_months.csv", delimiter=",", names=True, dtype=None, encoding="utf-8")
    t = t[t["river"] == "spey"]
    out, wide = [], float(t["width_m"].mean())
    for r in t:
        push = r["depth_m"] * r["speed_m_s"]
        f = FAST[level]
        out.append(WATER._replace(at_200=WATER.at_200 * f.chance(push), drowned=-np.log1p(-min(f.drowned(push), 0.999)) / (wide / 1000), round_m=0.0))  # it runs past both ends of the square
    return wide, out


def live(case, years, seed):
    wide, water = waters(case)
    n = round(SIDE / CELL)
    sq = Square(SIDE, CELL, seed)
    sq.land.wet = np.zeros((n, n))
    sq.land.wet[:, COL] = wide
    sq.land.walkable[:, COL] = False
    herd = Herd(sq.land, sq.standing(5), seed, 5)
    founders(herd, START, seed)
    herd.a["hx"] = herd.a["hx"] % ((COL - 1) * CELL)
    herd.a["cell"] = (herd.a["hy"] // CELL).astype(int) * n + (herd.a["hx"] // CELL).astype(int)
    first, group, lived, west, drowned, rows = [np.nan, np.nan], np.nan, 0.0, 0.0, 0, []
    for y in range(years):
        calves = 0
        for _ in range(12):
            sq.land.water = water[herd.month % 12]
            known = herd.next_id
            o = herd.step(sq.food(herd.month, herd.standing))
            east = herd.a["cell"] % n > COL
            home = herd.a["hx"] > (COL + 1) * CELL
            for s in (0, 1):
                if np.isnan(first[s]) and (east & (herd.a["sex"] == s) & (herd.a["mother"] < 0)).any():
                    first[s] = (herd.month - 5) / 12
            calves += int((east & (herd.a["ident"] >= known)).sum())
            lived += herd.n / 12
            west += (~east).sum() / 12
            drowned += int((o.deaths[:, 2] == 4).sum())
        hinds = int((home & east & (herd.a["sex"] == 0) & (herd.years > 1)).sum())
        if np.isnan(group) and hinds >= GROUP and calves:
            group = y + 1.0
        rows.append((herd.n, int(east.sum()), hinds, sq.land.swims[0].sum(), sq.land.swims[1].sum()))
        if herd.n == 0:
            break
    np.savez(f"out/chance/{case}_{seed}.npz", first=first, group=group, lived=lived, west=west, drowned=drowned, rows=np.array(rows), years=years)


def tell():
    cases = sorted({p.stem.rsplit("_", 1)[0] for p in Path("out/chance").glob("*.npz")})
    for case in cases:
        z = [np.load(p) for p in sorted(Path("out/chance").glob(f"{case}_*.npz"))]
        lived, west = sum(float(q["lived"]) for q in z), np.mean([q["west"] / len(q["rows"]) for q in z])
        s = np.array([q["rows"][-1, 3:] for q in z]).sum(0)
        rate = s.sum() / lived
        span = max(int(q["years"]) for q in z)
        f = np.array([np.nanmin(q["first"]) if np.isfinite(q["first"]).any() else np.inf for q in z])
        g = np.array([float(q["group"]) if np.isfinite(q["group"]) else np.inf for q in z])
        show = lambda v: " ".join("none" if np.isinf(x) else f"{x:.1f}" for x in np.quantile(v, (0.1, 0.5, 0.9), method="higher"))  # noqa: E731
        print(f"{case}: {len(z)} herds of {west:.0f} on the near bank, {span} years; crossings in 1,000 deer-years {1000 * rate:.2f} (hinds {s[0]}, stags {s[1]}), drowned in 1,000 {1000 * sum(int(q['drowned']) for q in z) / lived:.2f}")
        print(f"   years to the first deer, 10 50 90 %: {show(f)}, never in {np.isinf(f).sum()}; to the first breeding group: {show(g)}, never in {np.isinf(g).sum()}; first over was a stag in {np.mean([q['first'][1] < np.nan_to_num(q['first'][0], nan=np.inf) for q in z]):.0%}")


if __name__ == "__main__":
    Path("out/chance").mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "tell":
        tell()
    else:
        for seed in sys.argv[3:]:
            live(sys.argv[1], int(sys.argv[2]), int(seed))
