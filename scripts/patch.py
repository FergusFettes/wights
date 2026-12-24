"""Does the patch a hind lives on decide her winter? Rum's open years on weald's plants, breed=1 (docs/predictions.md 52).
scripts/patch.py NAME DRAW... [field=value ...]    out/patch/<NAME>_<draw>.npy: prime hinds each October: year, home x, y in m, kg, fat share, with calf, alive next June, share of greens within 500 m of home, deer within 500 m
scripts/patch.py tell NAME"""

import sys
from pathlib import Path

import numpy as np

if sys.argv[1] != "tell":
    from joint import build, draws, tiree

    from wights import Herd
    from wights.standin import AIR
    from wights.start import founders
    from wights.wealdplants import WealdPlants

    Path("out/patch").mkdir(parents=True, exist_ok=True)
    D, w = draws(), tiree()
    w |= {(1986, m): AIR[m] for m in range(12)}
    name, rest = sys.argv[1], sys.argv[2:]
    change = {k: float(v) for k, v in (a.split("=") for a in rest if "=" in a)}
    for i in (int(a) for a in rest if "=" not in a):
        s, p = build(D[i])
        s = s._replace(**{"breed": 1.0, **change})
        sq = WealdPlants(5000.0, 100.0, i % 5, p, w)
        h = Herd(sq.land, sq.standing(5), i % 5, 12 * 1974 + 5, s)
        founders(h, 430, i % 5, 88 / 206)
        yy, xx = (np.mgrid[0:50, 0:50] + 0.5) * 100
        rows = []
        for y in range(11):
            for m in range(12):
                if m == 4:
                    a, q = h.a, (h.a["sex"] == 0) & (h.years >= 2) & (h.years < 9)
                    who, hx, hy = a["ident"][q].copy(), a["hx"][q].copy(), a["hy"][q].copy()
                    near = (hx[:, None] - xx.ravel()) ** 2 + (hy[:, None] - yy.ravel()) ** 2 < 500**2
                    greens = (near * sq.frac[..., 0].ravel()).sum(1) / near.sum(1)
                    deer = ((hx[:, None] - a["hx"]) ** 2 + (hy[:, None] - a["hy"]) ** 2 < 500**2).sum(1)
                    keep = np.column_stack([np.full(len(who), y), hx, hy, h.kg[q], h.fat_share[q], a["calf"][q] >= 0, np.zeros(len(who)), greens, deer])
                h.step(sq.food(h.month, h.standing))
            keep[:, 6] = np.isin(who, h.a["ident"][h.a["alive"].astype(bool)])
            rows.append(keep)
        np.save(f"out/patch/{name}_{i}.npy", np.concatenate(rows))
else:
    rank = lambda v: np.argsort(np.argsort(v)).astype(float)  # noqa: E731
    worst, cc, spread, differ = [], [], [], []
    for f in sorted(Path("out/patch").glob(f"{sys.argv[2]}_*.npy"), key=lambda f: int(f.stem.split("_")[-1])):
        a = np.load(f)
        yrs = np.unique(a[:, 0])
        live = np.array([a[a[:, 0] == y, 6].mean() for y in yrs])
        b = a[a[:, 0] == yrs[live.argmin()]]
        block = (b[:, 1] // 1000 * 10 + b[:, 2] // 1000).astype(int)
        v = np.array([b[block == k, 6].mean() for k in np.unique(block) if (block == k).sum() >= 5])
        n = np.array([(block == k).sum() for k in np.unique(block) if (block == k).sum() >= 5])
        chance = np.sqrt((live.min() * (1 - live.min()) / n).mean()) if len(n) else np.nan
        c = [np.corrcoef(rank(b[:, k]), b[:, 6])[0, 1] if b[:, 6].std() > 0 and b[:, k].std() > 0 else np.nan for k in (7, 8, 3, 4, 5)]
        milk = a[a[:, 5] == 1]
        g = np.array([x.mean() for x in np.array_split(np.sort(milk[:, 3]), 12)])
        differ.append((g.std() / g.mean(), milk[:, 4].std() / milk[:, 4].mean()))
        worst.append(live.min())
        cc.append(c)
        spread.append((v.std(), chance))
        print(f"{f.stem:>3}: worst year {int(yrs[live.argmin()]) + 1974}, prime hinds alive {live.min():.2f}; by 1 km square from {v.min():.2f} to {v.max():.2f}, spread {v.std():.2f} (chance alone {chance:.2f}); greens near home {b[:, 7].min():.2f} to {b[:, 7].max():.2f}")
    print("middle: alive", np.median(worst).round(2), "; spread between squares, by chance alone", np.nanmedian(spread, 0).round(2))
    print("milk hinds in October, spread over mean: weight (the four hills 0.08 to 0.11), fat", np.median(differ, 0).round(3))
    print("goes with living through it (correlation): greens near, deer near, weight, fat, has a calf:", np.nanmedian(cc, 0).round(2))
