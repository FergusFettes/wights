"""Grass under trees as an input to the 1 km2 browsing rule (docs/predictions.md 86). python scripts/floor.py fit BODY SEED | BOX BODY ... -> out/floor/*.npz. WINTER=1 before it: the deer of 97, to out/stood97"""

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from browse_square import woods
from crash_rate import WORK
from joint import build, draws, measured

from wights import Herd, browse, hold
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import smooth
from wights.start import founders

COLS = ("body", "mix", "deer", "level", "seed", "land", "offer", "crowns", "grass", "floor", "round", "round_floor", "eaten", "stood")
WINTER = bool(os.environ.get("WINTER"))
OUT = Path("out/stood97" if WINTER else "out/stood")
SETTLE, READ = 3, 5
WOODS = dict(humber=99, lakes=98, breckland=97, rannoch=96, chalk=95, hill=94)


def by_km2(x):
    n = x.shape[0] // 10
    return x.reshape(n, 10, n, 10).mean((1, 3))


def round_about(x, land):
    """Mean over the land of the 5 x 5 km2 round each km2, within the map."""
    n = len(x)
    at = [[(slice(max(i - 2, 0), i + 3), slice(max(j - 2, 0), j + 3)) for j in range(n)] for i in range(n)]
    return np.array([[(x[a] * land[a]).sum() / land[a].sum() for a in r] for r in at])


def held(body, mix, deer, seed, kinds, crowns, on, floor):
    """kg of browse eaten per ha of cell a year, and the deer that stood, per km2 of land, for hold() only takes deer away. floor: kg per ha a year of grass where crowns are, by cell."""
    N = len(crowns)
    s, supply = build(draws()[body])
    if WINTER:
        s, supply = s._replace(sward=3.0, sward_june=8.0, heath_days=1.0, keep_least=0.30, keep_winter=0.9 * s.keep_winter, frail_at=7.1), measured(supply)
    land = Land(100.0, np.zeros((N, N)), kinds.sum(-1) > 0.5)
    p = Pasture(land, *np.moveaxis(kinds, -1, 0), seed=seed, supply=supply)
    p.lay(crowns, on.sum(-1))
    kept = p.age, p.last
    rich = p.rich() if supply.patch else 1.0
    p.yearly[..., 0] += p.cover[..., 3] * (floor - supply.wood[0]) * rich
    p._ungrazed()
    p.age, p.last = kept
    h = Herd(land, p.standing(0), seed, species=s._replace(**WORK, twig_mix=mix, one_day=1))
    founders(h, max(int(deer * land.walkable.sum() / 100), 60), seed=seed)
    eaten, stood = np.zeros((N, N)), 0.0
    for t in range(12 * (SETTLE + READ)):
        if t % 12 == 10:
            hold(h, deer)
        o = h.step(p.food(h.month, h.standing))
        if t >= 12 * SETTLE:
            eaten += o.eaten[..., 3] / h.ha / READ
            stood += h.n / land.walkable.sum() * 100 / 12 / READ
    return eaten, stood


def rows(body, mix, deer, level, seed, kinds, crowns, on, floor, out):
    """One row to a km2, all per ha of land."""
    eaten, stood = out
    land = by_km2(kinds.sum(-1))
    per = lambda x: by_km2(x) / np.maximum(land, 1e-9)  # noqa: E731
    w, g = per(crowns * kinds.sum(-1)), per(kinds[..., 0] * (1 - crowns))
    under = per(crowns * kinds.sum(-1) * floor)
    v = (land, per(on.sum(-1)), w, g, under / np.maximum(w, 1e-9), round_about(g, land), round_about(under, land), per(eaten))
    return [(body, mix, deer, level, seed, *(x.ravel()[k] for x in v), stood) for k in range(land.size) if land.ravel()[k] > 0.05]


def made_up(seed, level):
    """5 km of made-up ground; each km2 its own floor, a quarter to four times the level apart."""
    crowns, on = woods(seed)
    wet = smooth(np.random.default_rng([seed, 86]), 50, 5)
    low, mid = np.quantile(wet, [0.3, 0.6])
    kinds = np.stack([wet < low, wet >= mid, (wet >= low) & (wet < mid)], -1).astype(float)
    x = 2 ** np.random.default_rng([seed, 87]).uniform(-1, 1, (5, 5))
    return kinds, crowns, on, level * np.kron(x, np.ones((10, 10)))


def box(name, level):
    """A shared box, real ground, made-up woods over two fifths of it."""
    z = np.load(f"out/{name}_ground.npz")
    dry = z["names"] != "water"
    share, wet, base = z["share"][..., dry], np.clip(z["wet"][dry], 0, 1), np.clip(z["base"][..., dry], 0, 1)
    kinds = np.stack([(share * (1 - wet) * base).sum(-1), (share * (1 - wet) * (1 - base)).sum(-1), (share * wet).sum(-1)], -1)
    rng = np.random.default_rng([86, WOODS[name]])
    s = smooth(rng, len(kinds), 4)
    wood = (s >= np.quantile(s, 0.6)) * kinds.sum(-1)
    stems = 10 ** (2.6 + 0.6 * smooth(rng, len(kinds), 8))
    part = np.array([0.45, 0.15, 0.3, 0.1])
    on = wood[..., None] * browse.offer(stems[..., None, None] * part[:, None], 1.5, 2.0, 2000 * part)
    return kinds, (wood > 0) * np.clip(0.7 + 0.1 * smooth(rng, len(kinds), 6), 0.3, 0.95), on, level * 2 ** np.clip(smooth(rng, len(kinds), 15), -1, 1)


def on_box(name, job):
    body, mix, deer, level, seed = job
    g = box(name, level)
    return rows(*job, *g, held(body, mix, deer, seed, *g))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "fit":
        body, seed = int(sys.argv[2]), int(sys.argv[3])
        got = []
        for level, mix, deer in product((250, 800), (0.6, 2.0), (2, 5, 10)):
            g = made_up(seed, level)
            got += rows(body, mix, deer, level, seed, *g, held(body, mix, deer, seed, *g))
        np.savez(OUT / f"fit_{body}_{seed}.npz", rows=np.array(got))
    else:
        bodies = [int(b) for b in sys.argv[2:]]
        jobs = [(b, m, 5, v, 7) for b in bodies for m in (0.6, 2.0) for v in (250, 800)] + [(b, 0.6, d, 400, 7) for b in bodies for d in (2, 10)]
        jobs += [(b, 0.6, 5, 250, 8) for b in bodies]
        with ProcessPoolExecutor(int(os.environ.get("NUMBA_NUM_THREADS", 4))) as pool:
            got = [r for x in pool.map(partial(on_box, sys.argv[1]), jobs) for r in x]
        np.savez(OUT / f"{sys.argv[1]}_{'_'.join(map(str, bodies))}.npz", rows=np.array(got))
