"""Who dies in a bad winter, and how wide autumn fat is, in Rum's open years on weald's plants (docs/predictions.md 48).
scripts/who_dies.py DRAW...     out/who/<draw>.npz: deer alive at each count and lost by the next, by year, sex and class; weight and fat share of October's hinds
scripts/who_dies.py tell"""

import sys
from pathlib import Path

import numpy as np

CLASS = ("calf", "yearling", "2 to 8", "9 and over")
SEEN = {"calf": (7, 8), "yearling": (9, 10), "2 to 8": (11, 12)}

if sys.argv[1] != "tell":
    from joint import build, draws, tiree

    from wights import Herd
    from wights.standin import AIR
    from wights.start import founders
    from wights.wealdplants import WealdPlants

    Path("out/who").mkdir(parents=True, exist_ok=True)
    D, w = draws(), tiree()
    w |= {(1986, m): AIR[m] for m in range(12)}
    group = lambda y: np.digitize(y, (1, 2, 9))  # noqa: E731
    for i in map(int, sys.argv[1:]):
        s, p = build(D[i])
        sq = WealdPlants(5000.0, 100.0, i % 5, p, w)
        h = Herd(sq.land, sq.standing(5), i % 5, 12 * 1974 + 5, s)
        founders(h, 430, i % 5, 88 / 206)
        n, lost, fat = np.zeros((11, 2, 4)), np.zeros((11, 2, 4)), []
        for y in range(11):
            for m in range(12):
                if m == 4:  # the first of October, before winter
                    a, g = h.a, group(h.years)
                    who, sex = a["ident"].copy(), a["sex"].copy()
                    np.add.at(n[y], (sex, g), 1)
                    q = (sex == 0) & (h.years > 3)
                    fat += [(y, bool(c), k, f, x) for c, k, f, x in zip(a["calf"][q] >= 0, h.kg[q], h.fat_share[q], h.years[q], strict=True)]
                h.step(sq.food(h.month, h.standing))
            gone = ~np.isin(who, h.a["ident"][h.a["alive"].astype(bool)])
            np.add.at(lost[y], (sex[gone], g[gone]), 1)
        np.savez(f"out/who/{i}.npz", n=n, lost=lost, fat=np.array(fat, float))
else:
    files = sorted(Path("out/who").glob("*.npz"), key=lambda f: int(f.stem))
    z = [np.load(f) for f in files]
    n, lost = (np.array([q[k] for q in z]) for k in ("n", "lost"))
    hinds = 1 - lost[:, :, 0, 1:].sum(-1) / np.maximum(n[:, :, 0, 1:].sum(-1), 1)
    worst = hinds.argmin(1)
    rest = np.arange(11)[None] != worst[:, None]
    r = np.genfromtxt("data/rum_rates_building.csv", delimiter=",", skip_header=1)
    print(f"{len(z)} draws; worst winters begin in October of {np.bincount(worst + 1974)[1974:].tolist()} (1974 on)")
    print("alive from October to the next June, middle draw: worst winter | other winters | Rum's own worst and middle year")
    for sex, name in enumerate(("hinds", "stags")):
        for k, c in enumerate(CLASS):
            v = 1 - lost[:, :, sex, k] / np.maximum(n[:, :, sex, k], 1)
            v = np.where(n[:, :, sex, k] > 4, v, np.nan)
            seen = r[:, {"calf": 5, "yearling": 7, "2 to 8": 9, "9 and over": 11}[c] + sex]
            print(f"   {name} {c:10s} {np.nanmedian(v[np.arange(len(z)), worst]):.2f} | {np.nanmedian(np.where(rest, v, np.nan)):.2f} | {np.nanmin(seen):.2f} {np.nanmedian(seen):.2f}")
    for milk, name in ((1, "with calf"), (0, "without")):
        cv, mean, kg = [], [], []
        for q in z:
            f = q["fat"]
            for y in range(11):
                t = f[(f[:, 0] == y) & (f[:, 1] == milk) & (f[:, 4] < 9)]
                if len(t) > 9:
                    cv.append(t[:, 3].std() / t[:, 3].mean())
                    mean.append(t[:, 3].mean())
                    kg.append(t[:, 2].std() / t[:, 2].mean())
        print(f"   October hinds 4 to 8 {name}: fat share {np.median(mean):.3f}, spread over mean within a year {np.median(cv):.2f}; weight spread over mean {np.median(kg):.3f}")
