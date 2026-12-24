"""What stands for food in October and March, by year, beside prime hinds alive (docs/predictions.md 55).
scripts/winter_larder.py NAME DRAW... [field=value ...]     out/larder/<NAME>_<draw>.npy: deer per km2, green, dead, heather, wet green in October, the same four in March, mean air December to March, prime hinds alive next June
scripts/winter_larder.py tell NAME"""

import sys
from pathlib import Path

import numpy as np

if sys.argv[1] != "tell":
    from joint import build, draws, tiree

    from wights import Herd
    from wights.standin import AIR
    from wights.start import founders
    from wights.wealdplants import WealdPlants

    Path("out/larder").mkdir(parents=True, exist_ok=True)
    name, rest = sys.argv[1], sys.argv[2:]
    change = {k: float(v) for k, v in (a.split("=") for a in rest if "=" in a)}
    D, w = draws(), tiree()
    w |= {(1986, m): AIR[m] for m in range(12)}
    for i in (int(a) for a in rest if "=" not in a):
        s, p = build(D[i])
        sq = WealdPlants(5000.0, 100.0, i % 5, p, w)
        h = Herd(sq.land, sq.standing(5), i % 5, 12 * 1974 + 5, s._replace(**change))
        founders(h, 430, i % 5, 88 / 206)
        rows = []
        for y in range(11):
            row, air = [], []
            for _ in range(12):
                m = h.month % 12
                if m in (9, 2):
                    row += ([h.n / 25] if m == 9 else []) + list(h.standing.mean((0, 1)))
                if m == 9:
                    who = h.a["ident"][(h.a["sex"] == 0) & (h.years >= 2) & (h.years < 9)].copy()
                if m in (11, 0, 1, 2):
                    air.append(sq.air(h.month))
                h.step(sq.food(h.month, h.standing))
            rows.append([*row, np.mean(air), np.isin(who, h.a["ident"][h.a["alive"].astype(bool)]).mean()])
        np.save(f"out/larder/{name}_{i}.npy", rows)
else:
    rank = lambda v: np.argsort(np.argsort(v)).astype(float)  # noqa: E731
    a = np.array([np.load(f) for f in sorted(Path("out/larder").glob(f"{sys.argv[2]}_*.npy"))])
    live = a[..., -1]
    worst = np.argsort(live, 1)[:, 0]
    best = np.argsort(live, 1)[:, -5:]
    print(len(a), "draws. kg/ha over the hill, middle draw: worst winter | the five best")
    for k, n in enumerate(("deer per km2, October", "green grass, October", "dead grass, October", "heather, October", "wet green, October", "green grass, March", "dead grass, March", "heather, March", "wet green, March", "air, December to March", "prime hinds alive")):
        bad = a[np.arange(len(a)), worst, k]
        good = np.take_along_axis(a[..., k], best, 1).mean(1)
        print(f"  {n:24s} {np.median(bad):7.2f} | {np.median(good):7.2f}")
    green = a[..., 1] + a[..., 4]
    for n, v in (("deer", a[..., 0]), ("October green", green), ("deer per kg of October green", a[..., 0] / green), ("October dead", a[..., 2]), ("October heather", a[..., 3]), ("air", a[..., 9])):
        print(f"  goes with prime hinds alive, within a draw: {n:30s} {np.median([np.corrcoef(rank(x), rank(y))[0, 1] for x, y in zip(v, live)]):+.2f}")
