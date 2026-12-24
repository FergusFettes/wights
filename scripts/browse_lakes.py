"""browse.taken against the fine herd on the Lakes box, 10 km of real ground with made-up woods (docs/predictions.md 85). uv run python scripts/browse_lakes.py [BODY ...]; ground: out/lakes_ground.npz, from wold's open store"""

import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from browse_square import READ, SETTLE, TREES
from crash_rate import WORK
from joint import build, draws

from wights import Herd, browse, hold
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import smooth
from wights.start import founders

N, KM = 100, 10
BODIES, SEEDS, DEER = tuple(map(int, sys.argv[1:])) or (12, 21, 31), (5, 6), (2, 5, 10)


def km2(x):
    return x.reshape(KM, N // KM, KM, N // KM, *x.shape[2:]).mean((1, 3))


def ground():
    """Shares of grass, heath and wet were it bare; crowns; browse on offer by tree. Woods stand mostly on low ground, young and old mixed."""
    z = np.load("out/lakes_ground.npz")
    dry = z["names"] != "water"
    share, wet, base = z["share"][..., dry], np.clip(z["wet"][dry], 0, 1), np.clip(z["base"][..., dry], 0, 1)
    kinds = np.stack([(share * (1 - wet) * base).sum(-1), (share * (1 - wet) * (1 - base)).sum(-1), (share * wet).sum(-1)], -1)
    rng = np.random.default_rng([85, 99])
    low = -np.nan_to_num(z["height"])
    s = smooth(rng, N, 4) + 0.7 * (low - low.mean()) / low.std()
    wood = s >= np.quantile(s, 0.6)
    stems = 10 ** (2.6 + 0.6 * smooth(rng, N, 8))
    part = np.array([0.45, 0.15, 0.3, 0.1])  # of the stems, by tree
    on = wood[..., None] * browse.offer(stems[..., None, None] * part[:, None], 1.5, 2.0, 2000 * part)
    return kinds, wood * np.clip(0.7 + 0.1 * smooth(rng, N, 6), 0.3, 0.95), on


def one(job):
    """kg of browse eaten per ha a year, by cell, mean of the years read."""
    body, seed, deer = job
    kinds, crowns, on = ground()
    s, supply = build(draws()[body])
    land = Land(100.0, np.zeros((N, N)), kinds.sum(-1) > 0.5)
    p = Pasture(land, *np.moveaxis(kinds, -1, 0), seed=seed, supply=supply)
    p.lay(crowns, on.sum(-1))
    h = Herd(land, p.standing(0), seed, species=s._replace(**WORK, twig_mix=0.6, one_day=1))
    founders(h, max(deer * KM * KM, 60), seed=seed)
    eaten = np.zeros((N, N))
    for t in range(12 * (SETTLE + READ)):
        if t % 12 == 10:
            hold(h, deer)
        o = h.step(p.food(h.month, h.standing))
        if t >= 12 * SETTLE:
            eaten += o.eaten[..., 3] / h.ha / READ
    return job, eaten


def trees(eaten, on, choice):
    """Share bitten of each tree over the whole box."""
    return (browse.split(eaten, on, choice) * on).sum((0, 1)) / on.sum((0, 1))


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        got = dict(pool.map(one, product(BODIES, SEEDS, DEER)))
    kinds, crowns, on = ground()
    offer, w, g = km2(on.sum(-1)), km2(crowns), km2(kinds[..., 0] * (1 - crowns))
    pad = np.pad(g, 2, constant_values=np.nan)
    round_ = np.array([[np.nanmean(pad[i : i + 5, j : j + 5]) for j in range(KM)] for i in range(KM)])
    print(f"open grass {g.mean():.2f} of the box, {np.round(np.quantile(g, [0.1, 0.9]), 2)} by km2; crowns {w.mean():.2f}; offer {offer.mean():.1f} kg/ha, {np.round(np.quantile(offer, [0.1, 0.9]), 1)}")
    has = offer > 0.05
    choice = [browse.SCOTTISH[t] for t in TREES]
    for d in DEER:
        fine = {(b, s): km2(got[b, s, d]) for b in BODIES for s in SEEDS}
        mean = np.mean(list(fine.values()), 0)
        rule = {k: browse.taken(d, offer, w, g, round_, v) for k, v in browse.HELD.items()}
        share = lambda x: np.maximum(x[has] / offer[has], 1e-3)  # noqa: E731
        rms = lambda a, b: np.sqrt((np.log(share(a) / share(b)) ** 2).mean())  # noqa: E731
        twin = np.mean([rms(fine[b, 5], fine[b, 6]) for b in BODIES])
        off = np.mean([rms(rule["middle"], v) for v in fine.values()])
        apart = np.mean([rms(fine[a, 5], fine[b, 5]) for a, b in combinations(BODIES, 2)])
        cell = np.repeat(np.repeat(np.divide(rule["middle"], offer, out=np.zeros_like(offer), where=has), N // KM, 0), N // KM, 1) * on.sum(-1)
        tree_f, tree_r = np.mean([trees(got[b, s, d], on, choice) for b in BODIES for s in SEEDS], 0), trees(cell, on, choice)
        print(f"{d:2d} deer: eaten of offer, fine {mean.sum() / offer.sum():.3f} ({', '.join(f'{fine[b, 5].sum() / offer.sum():.3f}' for b in BODIES)}); rule " + ", ".join(f"{k} {v.sum() / offer.sum():.3f}" for k, v in rule.items()) + f"; middle over fine {rule['middle'].sum() / mean.sum():.2f} | rms log: rule {off:.2f}, twins {twin:.2f}, bodies {apart:.2f}, bar {1.25 * twin:.2f} | by tree fine {np.round(tree_f, 3)}, rule {np.round(tree_r, 3)}")
