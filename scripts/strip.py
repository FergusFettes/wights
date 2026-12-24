"""Fronts on a long strip with leaving for good: the fine model's runs (scripts/spread.py long=, far=3) and the 1 km form on the same ground and first deer (docs/predictions.md 62).
scripts/strip.py fine NAME | coarse DRAW... [leave=working] [seed=0] [tries=10] [bearings= hinds= stags= fall= dies= hinds_far=] [thin=1] [side=4] [long=100] [years=60]"""

import sys
from pathlib import Path

import numpy as np

from wights.coarse import LEAVING, Coarse, load


def tell(rows):
    """rows a year: sex, age in years, km east. Speed: of the furthest km with a hind of two or more per km2, whatever lies behind, between a fifth and four fifths of the strip."""
    front = np.maximum.accumulate([f for f, *_ in rows])
    a, b = 0.2 * LONG, 0.8 * LONG
    if front.max() < b:
        a, b = 0.0, front.max()
    y0, y1 = np.argmax(front >= a), np.argmax(front >= b)
    v = (b - a) / (y1 - y0) if y1 > y0 else front.max() / len(front)
    return v, front[::10].astype(int).tolist(), [r[1] for r in rows[::10]], rows[-1][2], rows[-1][3]


def year(sex, age, x):
    hind = np.bincount(x[(sex == 0) & (age >= 2)].astype(int), minlength=LONG)
    held = np.flatnonzero(hind >= SIDE)
    early = x < 0.2 * LONG
    return held.max() + 1 if len(held) else 0, int(hind.nonzero()[0].max(initial=-1) + 1), early.sum() / (0.2 * LONG * SIDE), (sex[early] == 0).mean() if early.any() else np.nan


def say(name, out):
    v, front, far, per, fem = out
    print(f"{name}: {v:.2f} km a year; front by ten years, km {front}, furthest hind {far}; at the end {per:.1f} deer per km2 behind, {fem:.2f} hinds")


if __name__ == "__main__":
    o = {k: v for k, v in (a.split("=") for a in sys.argv[2:] if "=" in a)}
    SIDE, LONG, T = int(o.get("side", 4)), int(o.get("long", 100)), int(o.get("years", 60))
    if sys.argv[1] == "fine":
        for f in sorted(Path("out/spread").glob(f"{sys.argv[2]}_*.npz")):
            r = np.load(f)["rows"]
            at = [r[r[:, 0] == y] for y in range(int(r[:, 0].max()) + 1)]
            say(f.stem, tell([year(q[:, 3], q[:, 4] // 365, np.clip(q[:, 5] / 1000, 0, LONG - 1e-6)) for q in at]))
    else:
        from joint import build, draws

        from wights.standin import Square

        speeds, dial = [], {k: float(o[k]) for k in ("bearings", "hinds", "stags", "fall", "dies", "hinds_far") if k in o}
        for i in (int(a) for a in sys.argv[2:] if "=" not in a):
            rates, seed = load(f"data/coarse/{i}.npz"), int(o.get("seed", 0))
            cover = Square((SIDE * 1000.0, LONG * 1000.0), 100.0, i + seed, build(draws()[i])[1]).cover
            room = cover.reshape(SIDE, 10, LONG, 10, -1).mean((1, 3)) @ rates.room
            leave = LEAVING[o.get("leave", "working")]._replace(round=1.0, **dial) if o.get("leave") != "none" else None
            tries = []
            for t in range(int(o.get("tries", 10))):
                rng, n = np.random.default_rng([i + seed, 59]), 40
                sex, age = (np.arange(n) % 4 == 3).astype(int), rng.integers(2, 9, n)
                c = Coarse(sex, age, rng.uniform(0, 0.5, n), rng.uniform(0, SIDE, n), room, rates, seed=100 + t, leaving=leave, thin=float(o.get("thin", 1)))
                rows = [year(sex, age, c.deer[3])]
                for _ in range(T):
                    c.step()
                    rows.append(year(c.deer[1], c.deer[2], c.deer[3]))
                tries.append(tell(rows))
            v = [a[0] for a in tries]
            say(f"draw {i}, middle of tries by speed ({min(v):.2f} to {max(v):.2f})", tries[int(np.argsort(v)[len(v) // 2])])
            speeds.append(np.median(v))
        print("middle by draw:", np.round(speeds, 2))
