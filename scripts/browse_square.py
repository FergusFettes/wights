"""What held herds take off the trees, km2 by km2 (docs/predictions.md 85): python scripts/browse_square.py run BODY SEED -> out/square/<body>_<seed>.npz, a row to each arm, year and km2; or: fit"""

import sys
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from crash_rate import WORK
from joint import build, draws

from wights import Herd, browse, hold
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import smooth
from wights.start import founders

N, KM, SETTLE, READ = 50, 5, 3, 5
TREES = ("birch", "rowan", "oak", "pine")
ARMS = tuple(product((2, 5, 10), (0.6, 2.0), (0, 1)))
COLS = ("deer", "twig_mix", "one_day", "body", "seed", "year", "km2", "offer", "crowns", "grass", "eaten", "stood", "young")
OUT = Path("out/square")


def km2(x):
    """Mean over each square of 1 km."""
    return x.reshape(KM, N // KM, KM, N // KM).mean((1, 3)).ravel()


def woods(seed):
    """Crowns and browse by tree, kg per ha of cell: each km2 has its own share of wood and of young stems, in patches some 300 m wide."""
    rng = np.random.default_rng([seed, 85])
    part, stems = rng.uniform(0, 1, KM * KM), 10 ** rng.uniform(1.5, 3.6, KM * KM)
    z = smooth(rng, N, 3)
    big = np.kron(np.arange(KM * KM).reshape(KM, KM), np.ones((N // KM, N // KM), int))
    wood = np.zeros((N, N), bool)
    for k in range(KM * KM):
        at = big == k
        wood[at] = z[at] >= np.quantile(z[at], 1 - part[k])
    q = len(TREES)
    small = stems[big][..., None, None] / q * np.ones((1, 1, q, 1))
    on = wood[..., None] * browse.offer(small, 1.5, 2.0, np.full((N, N, q), 2000 / q))
    return wood * rng.uniform(0.5, 0.9, KM * KM)[big], on


def run(body, seed):
    """All arms of one body and seed."""
    rows = []
    crowns, on = woods(seed)
    offer = on.sum(-1)
    wet = smooth(np.random.default_rng([seed, 86]), N, 5)
    low, mid = np.quantile(wet, [0.3, 0.6])
    s, supply = build(draws()[body])
    for deer, mix, one_day in ARMS:
        land = Land(100.0, np.zeros((N, N)), np.ones((N, N), bool))
        p = Pasture(land, wet < low, wet >= mid, (wet >= low) & (wet < mid), seed=seed, supply=supply)
        p.lay(crowns, offer)
        h = Herd(land, p.standing(0), seed, species=s._replace(**WORK, twig_mix=mix, one_day=one_day))
        founders(h, max(deer * KM * KM, 60), seed=seed)
        for y in range(SETTLE + READ):
            eaten, stood = np.zeros((N, N)), 0.0
            for m in range(12):
                if m == 10:
                    hold(h, deer)
                o = h.step(p.food(h.month, h.standing))
                eaten += o.eaten[..., 3] / h.ha
                stood += h.n / 12 / KM**2
            if y >= SETTLE:
                share = browse.split(eaten, on, [browse.SCOTTISH[t] for t in TREES])[..., 0]
                per = (km2(offer), km2(crowns), km2((wet < low) * (1 - crowns)), km2(eaten), km2(share * (offer > 0)) / np.maximum(km2(offer > 0), 1e-9))
                rows += [(deer, mix, one_day, body, seed, y, k, *(v[k] for v in per[:4]), stood, per[4][k]) for k in range(KM * KM)]
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez(OUT / f"{body}_{seed}.npz", rows=np.array(rows))


if __name__ == "__main__":
    run(int(sys.argv[2]), int(sys.argv[3]))
    print(sys.argv[2:], "done", flush=True)
