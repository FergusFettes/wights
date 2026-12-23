"""How far deer move in about 12 hours, build tracks against engine deer on dry ground: uv run --with numba --with scipy python scripts/norway_moves.py"""

import numpy as np
from norway_crossings import clean
from norway_daily import SLACK, STEP
from norway_gaps import build

from wights import RED_DEER, TRIPS, Herd
from wights.standin import Square
from wights.start import founders

FAR = (250, 500, 1000, 2000, 3000, 5000)


def tell(name, d, w=None):
    w = np.ones(len(d)) if w is None else w
    o = np.argsort(d)
    mid = d[o][np.searchsorted(np.cumsum(w[o]), w.sum() / 2)]
    print(f"{name}: middle {mid:.0f} m; moves beyond, of 1,000: " + ", ".join(f"{f} m {1000 * w[d > f].sum() / w.sum():.1f}" for f in FAR))


if __name__ == "__main__":
    water = np.load("out/norway/water.npz")["water"]
    deer, _ = build()
    got = {"f": [], "m": []}
    for t, e, n, _, sex in deer.values():
        t, e, n, _ = clean(t, e, n, water)
        i = np.unique(np.searchsorted(t, t[0] + 3600 * np.arange(0, (t[-1] - t[0]) / 3600, STEP)).clip(0, len(t) - 1))
        ok = np.abs(np.diff(t[i]) / 3600 - STEP) <= SLACK
        got[sex].append(np.hypot(np.diff(e[i]), np.diff(n[i]))[ok])
    for s, name in (("f", "hinds"), ("m", "stags")):
        tell(f"tracks, {name}", np.concatenate(got[s]))
    side, cell = 7200.0, 150.0
    n = round(side / cell)
    y, x = np.divmod(np.arange(n * n), n)
    d = cell * np.hypot(x[:, None] - x, y[:, None] - y)
    for s, name in ((0, "hinds"), (1, "stags")):
        sq = Square(side, cell, 0)
        sq.land.path, sq.land.trips = d, np.zeros(d.shape, np.int64)
        h = Herd(sq.land, sq.standing(5), 1, 5, RED_DEER._replace(**TRIPS["off"]))
        founders(h, 60, 1)
        h.a["sex"][:] = s
        for _ in range(3):
            h.step(sq.food(h.month, h.standing))
        tell(f"engine, {name}", d.ravel(), sq.land.trips.ravel().astype(float))
