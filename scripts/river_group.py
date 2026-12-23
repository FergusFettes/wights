"""What the first breeding group over a rarely crossed river waits for (docs/predictions.md 40).
uv run python scripts/river_group.py PASTURE CHANCE YEARS SEED...     PASTURE: steady or d6, with +1 or +2 for Species.party; out/group/<PASTURE>_<CHANCE>_<SEED>.npz
uv run python scripts/river_group.py tell"""

import sys
from pathlib import Path

import numpy as np
from joint import build, draws
from river_chance import CELL, COL, GROUP, SIDE, START, waters

from wights import RED_DEER, Herd
from wights.standin import Square, Supply
from wights.start import founders


def live(pasture, chance, years, seed):
    wide, water = waters(chance)
    n = round(SIDE / CELL)
    place, _, party = pasture.partition("+")
    species, supply = (RED_DEER, Supply(vary_growth=0.0, vary_air=0.0)) if place == "steady" else build(draws()[int(place[1:])])
    species = species._replace(party=int(party or 0))
    sq = Square(SIDE, CELL, seed, supply)
    sq.land.wet = np.zeros((n, n))
    sq.land.wet[:, COL] = wide
    sq.land.walkable[:, COL] = False
    sq.land.water = water[0]
    herd = Herd(sq.land, sq.standing(5), seed, 5, species)
    founders(herd, START, seed)
    herd.a["hx"] = herd.a["hx"] % ((COL - 1) * CELL)
    herd.a["cell"] = (herd.a["hy"] // CELL).astype(int) * n + (herd.a["hx"] // CELL).astype(int)
    over, group = [], np.nan  # by month: near bank, over, hinds over of two or more, those carrying, stags over of three or more
    for y in range(years):
        calves = 0
        for _ in range(12):
            known = herd.next_id
            herd.step(sq.food(herd.month, herd.standing))
            a, east = herd.a, herd.a["cell"] % n > COL
            hind, stag = east & (a["sex"] == 0) & (herd.years >= 2), east & (a["sex"] == 1) & (herd.years >= 3)
            calves += int((east & (a["ident"] >= known)).sum())
            over.append(((~east).sum(), east.sum(), hind.sum(), (hind & (a["conceived"] >= 0)).sum(), stag.sum()))
        settled = east & (a["hx"] > (COL + 1) * CELL) & (a["sex"] == 0) & (herd.years > 1)
        if settled.sum() >= GROUP and calves:
            group = y + 1.0
            break
        if herd.n == 0:
            break
    np.savez(f"out/group/{pasture}_{chance}_{seed}.npz", over=np.array(over), group=group, years=years, swims=sq.land.swims.sum())


def spells(over):
    """(start, end) in months of each time with deer over; the end is the first empty month, or the end of the run."""
    on = np.r_[False, over[:, 1] > 0, False].astype(int)
    d = np.diff(on)
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


def tell():
    show = lambda v: " ".join("none" if np.isinf(x) else f"{x:.1f}" for x in np.quantile(v, (0.1, 0.5, 0.9), method="higher"))  # noqa: E731
    for case in sorted({p.stem.rsplit("_", 1)[0] for p in Path("out/group").glob("*.npz")}):
        z = [np.load(p) for p in sorted(Path("out/group").glob(f"{case}_*.npz"))]
        first, group, near, kinds, inside, before, both = [], [], [], {}, [], [], []
        for q in z:
            o, s = q["over"], spells(q["over"])
            near.append(o[:, 0].mean())
            first.append(s[0][0] / 12 if s else np.inf)
            group.append(float(q["group"]) if np.isfinite(q["group"]) else np.inf)
            for i, (a, b) in enumerate(s):
                won = np.isfinite(q["group"]) and i == len(s) - 1
                who = "both" if o[a, 2] and o[a, 4] else "carrying hind" if o[a, 3] else "hind" if o[a, 2] else "stag" if o[a, 4] else "young"
                k = kinds.setdefault(who, [0, 0])
                k[0] += 1
                k[1] += won
                if won:
                    inside.append((b - a) / 12)
                    before.append((a - s[0][0]) / 12)
                    t = np.flatnonzero((o[a:b, 2] > 0) & (o[a:b, 4] > 0))
                    both.append(t[0] / 12 if len(t) else np.nan)
        dead = sum(q["over"][-1, :2].sum() == 0 for q in z)
        n, w = (sum(k[i] for k in kinds.values()) for i in (0, 1))
        print(f"{case}: {len(z)} herds of {np.mean(near):.0f} on the near bank, died out {dead}; years to first deer {show(first)}, never {np.isinf(first).sum()}; to a group {show(group)}, never {np.isinf(group).sum()}")
        print(f"   spells {n}, ending in a group {w}; begun by (spells, groups): {kinds}")
        if inside:
            print(f"   of the wait from first deer to group, middle years: failed spells and empty time {np.median(before):.1f}, the spell that worked {np.median(inside):.1f}, of it until both sexes were grown there {np.nanmedian(both):.1f}")


if __name__ == "__main__":
    Path("out/group").mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "tell":
        tell()
    else:
        for seed in sys.argv[4:]:
            live(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(seed))
