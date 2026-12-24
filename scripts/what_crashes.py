"""Which of the numbers drawn go with a deep worst winter. Tells about the model, picks nothing. scripts/what_crashes.py NAME..."""

import sys

import numpy as np
from joint import build, draws

GOOD = (0, 3, 5, 6, 8, 11, 12, 13, 18, 20, 22, 23, 27, 31, 32, 35, 39)
rank = lambda v: np.argsort(np.argsort(v)).astype(float)  # noqa: E731


def worst(name):
    out = []
    for i in GOOD:
        a = np.load(f"out/patch/{name}_{i}.npy")
        out.append(min(a[a[:, 0] == y, 6].mean() for y in np.unique(a[:, 0])))
    return np.array(out)


if __name__ == "__main__":
    v = {n: worst(n) for n in sys.argv[1:]}
    for n, x in v.items():
        print(n, "prime hinds alive in the worst winter", np.quantile(x, (0.1, 0.5, 0.9)).round(3), "mean", x.mean().round(3))
    a, b = (v[n] for n in list(v)[:2])
    rng = np.random.default_rng(0)
    d = b - a
    print("change, draw by draw: middle", np.median(d).round(3), "mean", d.mean().round(3), "range by redrawing", np.quantile(rng.choice(d, (9999, len(d))).mean(1), (0.05, 0.95)).round(3), "up in", (d > 0).sum(), "of", len(d))
    D = draws()
    bodies = [build(D[i]) for i in GOOD]
    cols = {}
    for part in (0, 1):
        for f in getattr(bodies[0][part], "_fields", None) or vars(bodies[0][part]):
            x = [getattr(z[part], f) for z in bodies]
            if all(isinstance(k, (int, float, np.floating)) for k in x) and np.std(x) > 0:
                cols[f] = np.array(x, float)
    both = rank(a + b)
    c = sorted(((np.corrcoef(rank(x), both)[0, 1], k) for k, x in cols.items()), key=lambda t: -abs(t[0]))
    print(len(c), "numbers vary; by chance alone the largest of so many would be about", np.round(np.median([max(abs(np.corrcoef(rank(rng.random(17)), both)[0, 1]) for _ in c) for _ in range(500)]), 2))
    for r, k in c[:8]:
        print(f"  {k:14s} {r:+.2f}   from {cols[k].min():.3g} to {cols[k].max():.3g}")
