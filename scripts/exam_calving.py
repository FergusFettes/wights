"""Rum's exam for the breeding brake: calving of milk and yeld hinds as hinds grow in number (docs/predictions.md 49).
scripts/exam_calving.py NAME DRAW... [field=value ...]     out/exam/<NAME>_<draw>.npy: by year hinds per km2, milk hinds, of them calving, yeld hinds, of them calving, mean October weight and fat of each
scripts/exam_calving.py tell NAME..."""

import sys
from pathlib import Path

import numpy as np

if sys.argv[1] != "tell":
    from joint import build, draws, tiree

    from wights import Herd
    from wights.standin import AIR
    from wights.start import founders
    from wights.wealdplants import WealdPlants

    Path("out/exam").mkdir(parents=True, exist_ok=True)
    name, rest = sys.argv[1], sys.argv[2:]
    change = {k: float(v) for k, v in (a.split("=") for a in rest if "=" in a)}
    D, w = draws(), tiree()
    w |= {(1986, m): AIR[m] for m in range(12)}
    for i in (int(a) for a in rest if "=" not in a):
        s, p = build(D[i])
        s = s._replace(**change)
        sq = WealdPlants(5000.0, 100.0, i % 5, p, w)
        h = Herd(sq.land, sq.standing(5), i % 5, 12 * 1974 + 5, s)
        founders(h, 430, i % 5, 88 / 206)
        out = np.full((11, 9), np.nan)
        for y in range(11):
            out[y, 0] = ((h.a["sex"] == 0) & (h.years >= 1)).sum() / 25
            for m in range(12):
                if m == 4:  # the first of October
                    a = h.a
                    f = (a["sex"] == 0) & (h.years > 3)
                    milk, yeld = a["ident"][f & (a["calf"] >= 0)].copy(), a["ident"][f & (a["calf"] < 0)].copy()
                    out[y, 5:9] = h.kg[f & (a["calf"] >= 0)].mean(), h.fat_share[f & (a["calf"] >= 0)].mean(), h.kg[f & (a["calf"] < 0)].mean(), h.fat_share[f & (a["calf"] < 0)].mean()
                if m == 11:
                    alive = h.a["ident"].copy()
                    first = h.next_id
                h.step(sq.food(h.month, h.standing))
            sq2, dams = h.a, h.a["dam"][h.a["ident"] >= first]
            for k, who in ((1, milk), (3, yeld)):
                who = who[np.isin(who, alive)]
                out[y, k], out[y, k + 1] = len(who), (np.isin(who, h.a["ident"][h.a["conceived"] >= 0]) | np.isin(who, dams)).sum()
        np.save(f"out/exam/{name}_{i}.npy", out)
else:
    r = np.genfromtxt("data/rum_calving_1985paper.csv", delimiter=",", skip_header=1)
    line = lambda x, y: np.polyfit(x, y, 1)[0]  # noqa: E731
    print(f"Rum: change for each hind per km2: milk {line(r[:, 1] / 12, r[:, 3]):+.3f}, yeld {line(r[:, 1] / 12, r[:, 4]):+.3f}; under 9 hinds milk {r[r[:, 1] < 108, 3].mean():.2f} yeld {r[r[:, 1] < 108, 4].mean():.2f}; over 12.5 milk {r[r[:, 1] > 150, 3].mean():.2f} yeld {r[r[:, 1] > 150, 4].mean():.2f}")
    for name in sys.argv[2:]:
        z = [np.load(f) for f in sorted(Path("out/exam").glob(f"{name}_*.npy"))]
        q = lambda v: np.round(np.nanquantile(v, (0.1, 0.5, 0.9)), 3)  # noqa: E731
        slope = np.array([[line(o[ok, 0], o[ok, k + 1] / o[ok, k]) for k in (1, 3)] for o in z for ok in [(o[:, 1] > 9) & (o[:, 3] > 9)] if ok.sum() > 4])
        a = np.concatenate(z)
        share = lambda few, k: a[few, k + 1].sum() / max(a[few, k].sum(), 1)  # noqa: E731
        lo, hi = a[:, 0] < 9, a[:, 0] > 12.5
        print(f"{name}: {len(z)} draws; milk {q(slope[:, 0])}, yeld {q(slope[:, 1])}; under 9 hinds milk {share(lo, 1):.2f} yeld {share(lo, 3):.2f}; over 12.5 milk {share(hi, 1):.2f} yeld {share(hi, 3):.2f}")
        h = np.array([o[:, 0] for o in z])
        print(f"   hinds 1984 over 1974 {q(h[:, -1] / h[:, 0])}, Rum 2.20; worst year {q((h[:, 1:] / h[:, :-1]).min(1))}, Rum 0.94; most hinds per km2 {q(h.max(1))}, Rum 13.8 to 1983")
        print(f"   October, under 9 | over 12.5 hinds: milk hinds {np.nanmean(a[lo, 5]):.1f} | {np.nanmean(a[hi, 5]):.1f} kg, fat {np.nanmean(a[lo, 6]):.3f} | {np.nanmean(a[hi, 6]):.3f}; yeld {np.nanmean(a[lo, 7]):.1f} | {np.nanmean(a[hi, 7]):.1f} kg, fat {np.nanmean(a[lo, 8]):.3f} | {np.nanmean(a[hi, 8]):.3f}")
