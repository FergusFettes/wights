"""Base flow index from the land above a gauge, one or two terms, build gauges only, scored with whole hydrometric areas left out and the terms chosen anew in
every fold (docs/predictions.md 37). uv run python scripts/base_flow_rule.py"""

import csv
from itertools import combinations

import numpy as np

NAMES = ("rain", "peat", "gravel", "bare", "igneous", "sandstone", "winter", "loch")


def load():
    land = {r["id"]: r for r in csv.DictReader(open("data/basins_scotland.csv"))}
    seen = [r for r in csv.DictReader(open("data/base_flow.csv"))]
    x = np.array([[float(land[r["id"]][k]) for k in NAMES] for r in seen])
    x[:, 0] = np.log(x[:, 0] / 1000)
    return [r["id"] for r in seen], x, np.array([float(r["index"]) for r in seen])


def fit(x, y, terms):
    return np.linalg.lstsq(np.c_[np.ones(len(y)), x[:, terms]], y, rcond=None)[0]


def tell(x, terms, b):
    return b[0] + x[:, terms] @ b[1:]


def left_out(x, y, area, terms):
    out = np.empty(len(y))
    for a in np.unique(area):
        k = area == a
        out[k] = tell(x[k], terms, fit(x[~k], y[~k], terms))
    return out


def choose(x, y, area):
    sets = [list(t) for n in (1, 2) for t in combinations(range(len(NAMES)), n)]
    err = [np.sqrt(np.mean((left_out(x, y, area, t) - y) ** 2)) for t in sets]
    return [(sets[i], err[i]) for i in np.argsort(err)]


if __name__ == "__main__":
    ids, x, y = load()
    area = np.array([int(i) // 1000 for i in ids])
    print(len(y), "gauges in", len(np.unique(area)), "areas; spread of the index", y.std().round(3))
    best = choose(x, y, area)
    for t, e in best[:6] + [b for b in best if len(b[0]) == 1][:3]:
        print(f"  {' + '.join(NAMES[i] for i in t):22s} error {e:.3f}")
    honest, picks = np.empty(len(y)), []
    for a in np.unique(area):
        k = area == a
        t = choose(x[~k], y[~k], area[~k])[0][0]
        picks.append(" + ".join(NAMES[i] for i in t))
        honest[k] = tell(x[k], t, fit(x[~k], y[~k], t))
    e = honest - y
    print(f"chosen anew in every fold: error {np.sqrt((e**2).mean()):.3f}, share of variance {1 - (e**2).mean() / y.var():.2f}, right side of 0.5 for {((honest > 0.5) == (y > 0.5)).mean():.0%}")
    print("  picks:", {p: picks.count(p) for p in dict.fromkeys(picks)})
    t = best[0][0]
    print("rule on all:", [NAMES[i] for i in t], fit(x, y, t).round(3))
    for i in np.argsort(-np.abs(e))[:6]:
        print(f"  worst: {ids[i]} seen {y[i]:.2f}, told {honest[i]:.2f}")
