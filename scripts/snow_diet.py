"""Winter diet under the snow that lay: Poland's three forests, 1964 to 1966 (Dzieciolowski 1967, table 6; snow by IMGW, by the librarian), and the oak wood of Arc-en-Barrois in January 1985 (Picard and others 1991) (docs/predictions.md 110).
WINTER=1 [BARE=1] uv run python scripts/snow_diet.py OUT.npy BODY,BODY..  |  snow_diet.py tell OUT.npy"""

import csv
import sys
from itertools import product

import numpy as np
from wood_diet import months

WHERE = ("none", "PSZCZYNA", "TOMASZÓW LUBELSKI", "TARNOGRÓD", "PRABUTY")
TAKEN = {11: 547, 0: 1973, 1: 1599}  # what he saw in December, January, February (table 1)


def lying(station):
    """cm by day for each month told, from days lying, days over 20 and 30 cm, their mean and the most: deep days first."""
    out = {}
    for r in csv.DictReader(open("data/snow_poland_1964_66.csv")):
        if r["station"] != station:
            continue
        n, d30, d20, top, mean = int(r["days_lying"]), int(r["days_30plus"]), int(r["days_20plus"]), float(r["max_cm"]), float(r["mean_cm_on_lying_days"])
        cm = np.r_[np.linspace(max(top, 30), 30, d30), np.linspace(min(top, 29), 20, d20 - d30), np.zeros(n - d20)]
        cm[d20:] = np.clip((mean * n - cm.sum()) / max(n - d20, 1), 1, min(top, 19))
        y, m = map(int, r["month"].split("-"))
        out[(y, m - 1)] = cm
    return out


if __name__ == "__main__" and sys.argv[1] == "tell":
    R = np.load(sys.argv[2])
    print("real: Poland, trees and dwarf shrubs 0.96, grass and herbs 0.02; oak wood, woody of woody and grass: January 1985 0.87, February 0.49")
    for w, name in enumerate(WHERE):
        for mix in (0.6, 1.0):
            v = R[(R[:, 1] == w) & (R[:, 2] == mix)][:, 3:]
            v = v[~np.isnan(v[:, 0])]  # a herd that died out ate nothing
            print(f"{name:18s} {mix}: grass {np.median(v[:, 0]):.2f} ({v[:, 0].min():.2f} to {v[:, 0].max():.2f}), dwarf shrubs {np.median(v[:, 1]):.2f}, trees {np.median(v[:, 2]):.2f}, {len(v)} herds")
    for w, name in ((10, "oak wood, bare"), (11, "oak wood, 13 cm")):
        for mix in (0.6, 1.0):
            v = R[(R[:, 1] == w) & (R[:, 2] == mix)][:, 3]
            print(f"{name:18s} {mix}: woody {np.median(v):.2f} ({v.min():.2f} to {v.max():.2f})")
elif __name__ == "__main__":
    from os import environ

    rows = []
    for b, mix, (w, name) in product(map(int, sys.argv[2].split(",")), (0.6, 1.0), enumerate(WHERE)):
        cm = lying(name)
        bare = environ.get("BARE", "0")
        environ["SUPPLY"] = '{"stand":1,"thick":1,"berry":325,"bare":%s}' % bare
        # two winters after a year to settle; month 0 is January 1964
        got = [months(b, 800, 200, mix=mix, years=(k, 1), snow=lambda t: cm.get((1964 + t // 12, t % 12), ()))[0] for k in (1, 2)]
        one = {m: [g[m] for g in got if m != 11 or g is got[0]] for m in TAKEN}
        one[11] = [months(b, 800, 200, mix=mix, years=(0, 1), snow=lambda t: cm.get((1964 + t // 12, t % 12), ()))[0][11], got[0][11]]
        d = sum(TAKEN[m] * np.mean([x / x.sum() for x in one[m]], 0) for m in TAKEN) / sum(TAKEN.values())
        rows.append([b, w, mix, d[0] + d[1], d[2], d[3]])
    environ["SUPPLY"] = '{"stand":1,"thick":1,"bare":%s}' % environ.get("BARE", "0")
    for b, mix, w in product(map(int, sys.argv[2].split(",")), (0.6, 1.0), (10, 11)):
        a = np.mean([months(b, f, 200, heath=0.0, per_km2=7.5, mix=mix, years=(1, 1), snow=lambda t: np.full(28, 13.0) if w == 11 and t == 12 else ())[0][0] for f in (300, 800)], 0)
        rows.append([b, w, mix, a[3] / a[[0, 1, 3]].sum(), 0, 0])
    np.save(sys.argv[1], np.array(rows))
