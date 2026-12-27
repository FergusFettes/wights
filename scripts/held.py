"""A herd held at 2, 5, 10 or 20 deer per km2, or left alone, for each of the bodies in use (docs/predictions.md 74, again in 84). uv run python scripts/held.py [loop | weald [NUMBER ...]]
loop: the working body on the stand-in's own ground, as docs/loop.md has it, a seed for each body. weald: on weald's plants, where the bodies were picked; 25 years, with uv run --with "weald @ git+https://github.com/FergusFettes/weald@08528d6"."""

import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "checks")]
from bodies import DRAWS
from crash_rate import KM2, WORK, N
from joint import build, draws

from wights import RED_DEER, Herd, hold
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import Supply
from wights.start import founders

ON = next((w for w in ("loop", "weald") if w in sys.argv), "stand-in")
AT = tuple(float(v) for v in sys.argv[2:]) or (2, 5, 10, 20, None)
FIRST, POOR = (8, 24) if ON == "weald" else (20, 40)
WHAT = ("holds", "prime hinds alive", "calves alive", "milk hinds calving", "yeld hinds calving", "fat % with a calf", "fat % without", "worst usual winter", "winter after the poor year", "taken a year", "deer per km2 in October")


def one(job):
    """Counts by autumn from FIRST to POOR; hinds in milk and yeld are told before any are taken, deaths are of those left."""
    d, at = job
    s, supply = (RED_DEER, Supply()) if ON == "loop" else build(draws()[d])
    if ON == "weald":
        from wights.wealdplants import WealdPlants

        p, t0 = WealdPlants(5000.0, 100.0, d % 5, supply), 5
    else:
        p, t0 = Pasture(Land(250.0, np.zeros((N, N)), np.ones((N, N), bool)), 0.34, 0.33, 0.33, seed=d, supply=replace(supply, chill=0.0) if ON == "stand-in" else supply), 0
    dealt = p.year
    p.year = lambda y, spread=None: 0.6 if y == POOR else dealt(y, spread)
    if t0 == 0:
        p.lay(np.random.default_rng([d, 8]).uniform(0.2, 0.8, (N, N)))
    h = Herd(p.land, p.standing(t0), d, t0, species=s._replace(**WORK))
    founders(h, 100, seed=d)
    rows = []
    for t in range(t0, 12 * (POOR + 1) + 6):
        y, m = divmod(t, 12)
        if m == 5 and y > FIRST:  # the first of June
            a = h.a
            here = a["ident"]
            dams = np.union1d(a["dam"][here >= first], here[a["conceived"] >= 0])
            sort = [w[np.isin(w, here)] for w in (milk, yeld)]
            rows.append([had, stood, *(v for w in (prime, calves) for v in (len(w), np.isin(w, here).sum())), *(v for w in sort for v in (len(w), np.isin(w, dams).sum())), *fat, 1 - np.isin(left, here).mean()])
        if m == 10:  # the end of October
            a, old = h.a, (h.a["sex"] == 0) & (h.years > 3)
            q = old & (a["calf"] >= 0)
            milk, yeld = a["ident"][q], a["ident"][old & ~q]
            fat = [100 * h.fat_share[k].mean() if k.any() else np.nan for k in (q, old & ~q)]
            had = h.n
            if at is not None:
                hold(h, at)
            stood, left, first = h.n, h.a["ident"].copy(), h.next_id
            prime = left[(h.a["sex"] == 0) & (h.years >= 2) & (h.years < 9)]
            calves = left[h.years < 1]
        if h.n == 0:
            return job, np.full(len(WHAT), np.nan)
        h.step(p.food(h.month, h.standing))
    r = np.array(rows, float)
    u, last = r[:-1], r[-1]
    part = lambda k: u[:, k + 1].sum() / max(u[:, k].sum(), 1)  # noqa: E731
    return job, np.array([np.nan if at is None else (u[:, 1] >= 0.9 * at * KM2).mean(), part(2), part(4), part(6), part(8), np.nanmean(u[:, 10]), np.nanmean(u[:, 11]), u[:, 12].max(), last[12], (1 - u[:, 1] / u[:, 0]).mean(), u[:, 0].mean() / KM2])


if __name__ == "__main__":
    with ProcessPoolExecutor(3 if ON == "weald" else 4) as pool:
        got = dict(pool.map(one, product(DRAWS, AT)))
    all_ = np.array([[got[d, at] for d in DRAWS] for at in AT])
    np.save(f"out/held_{ON}.npy", all_)
    print("| middle body (worst body) | " + " | ".join("alone" if a is None else str(a) for a in AT) + " |\n|" + "---|" * (len(AT) + 1))
    for k, w in enumerate(WHAT):
        bad = np.nanmax if k in (7, 8, 9) else np.nanmin
        dp = 1 if k in (5, 6, 10) else 2
        print(f"| {w} | " + " | ".join("" if np.isnan(all_[i, :, k]).all() else f"{np.nanmedian(all_[i, :, k]):.{dp}f} ({bad(all_[i, :, k]):.{dp}f})" for i in range(len(AT))) + " |")
    print("died out:", [int(np.isnan(all_[i, :, 1]).sum()) for i in range(len(AT))])
