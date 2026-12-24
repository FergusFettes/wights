"""Which of a body's numbers decide how much it browses: draws of joint.py held at 5 per km2 on one made-up ground, one day's biting (docs/predictions.md 85). uv run python scripts/browse_why.py"""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from browse_square import KM, READ, SETTLE, N, woods
from crash_rate import WORK
from joint import NAMES, build, draws

from wights import Herd, hold
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import smooth
from wights.start import founders

SEED, DEER = 1, 5


def one(row):
    """Share of the browse on offer eaten, deer standing."""
    crowns, on = woods(SEED)
    offer = on.sum(-1)
    wet = smooth(np.random.default_rng([SEED, 86]), N, 5)
    low, mid = np.quantile(wet, [0.3, 0.6])
    s, supply = build(row)
    land = Land(100.0, np.zeros((N, N)), np.ones((N, N), bool))
    p = Pasture(land, wet < low, wet >= mid, (wet >= low) & (wet < mid), seed=SEED, supply=supply)
    p.lay(crowns, offer)
    h = Herd(land, p.standing(0), SEED, species=s._replace(**WORK, twig_mix=0.6, one_day=1))
    founders(h, DEER * KM * KM, seed=SEED)
    eaten = stood = 0.0
    for t in range(12 * (SETTLE + READ)):
        if t % 12 == 10:
            hold(h, DEER)
        o = h.step(p.food(h.month, h.standing))
        if t >= 12 * SETTLE:
            eaten += o.eaten[..., 3].sum() / h.ha / offer.sum() / READ
            stood += h.n / KM**2 / 12 / READ
    return eaten, stood


if __name__ == "__main__":
    D = draws()
    with ProcessPoolExecutor(4) as pool:
        got = np.array(list(pool.map(one, D, chunksize=5)))
        ok = got[:, 1] >= 4
        y = np.log(got[ok, 0] / got[ok, 1])
        print(f"{ok.sum()} of {len(D)} bodies stood at 4 or more; share eaten, a deer: tenths {np.round(np.exp(np.quantile(y, [0.1, 0.5, 0.9])), 3)}")
        x = (D[ok] - D.mean(0)) / D.std(0)
        beta = np.linalg.lstsq(np.c_[x, np.ones(len(x))], y, rcond=None)[0]
        r2 = 1 - ((y - np.c_[x, np.ones(len(x))] @ beta) ** 2).mean() / y.var()
        print(f"a line in all {len(NAMES)} tells {r2:.2f} of the spread")
        for i in np.argsort(-np.abs(beta[:-1]))[:8]:
            print(f"  {NAMES[i]:12s} {beta[i]:+.2f} a sd, alone tells {np.corrcoef(x[:, i], y)[0, 1] ** 2:.2f}")
        a, b = D[22], D[3]
        rows = [a, b] + [np.where(np.arange(len(a)) == i, b, a) for i in range(len(a))]
        v = np.array(list(pool.map(one, rows)))
        v = v[:, 0] / v[:, 1]
        print(f"body 22 {v[0]:.4f}, body 3 {v[1]:.4f} a deer; body 22 with one number of body 3:")
        for i in np.argsort(-np.abs(np.log(v[2:] / v[0])))[:6]:
            print(f"  {NAMES[i]:12s} {a[i]:.3g} to {b[i]:.3g}: x{v[2 + i] / v[0]:.2f}")
