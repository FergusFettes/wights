"""Share of a wood's browse that deer take, by kind of wood and deer per km2 (docs/predictions.md 67, 68). Usage: young_wood.py young|closed|mixed BODY..."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from joint import build, draws

from wights import Herd, browse
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import smooth
from wights.start import founders

TREES = ("birch", "rowan", "oak", "pine")
N, KM2 = 30, 9.0
MIX = float(os.environ.get("TWIG_MIX", 0.6))
# share of the ground, crowns over it, stems/ha within reach of 1.5 cm and 2 m, seedlings/ha. Assumed
WOODS = {"young": (0.3, 0.5, 3000, 3000), "closed": (0.9, 0.85, 100, 1500), "mixed": (0.6, 0.65, 800, 2500)}
SETTLE, READ = 3, 2


def run(job):
    """One herd, five years; shares over the wood's cells."""
    kind, body, per_km2 = job
    part, crowns, stems, seedlings = WOODS[kind]
    z = smooth(np.random.default_rng([body, 9]), N, 3)
    wood = z >= np.quantile(z, 1 - part)
    wet = smooth(np.random.default_rng([body, 10]), N, 5)
    low, mid = np.quantile(wet, [0.3, 0.6])
    land = Land(100.0, np.zeros((N, N)), np.ones((N, N), bool))
    s, supply = build(draws()[body])
    p = Pasture(land, wet < low, wet >= mid, (wet >= low) & (wet < mid), seed=body, supply=supply)
    q = len(TREES)
    offer = wood[..., None] * browse.offer(np.full((q, 1), stems / q), np.full((q, 1), 1.5), np.full((q, 1), 2.0), np.full(q, seedlings / q))
    p.lay(crowns * wood, offer.sum(-1))
    h = Herd(land, p.standing(0), body, species=s._replace(breed=1.0, build=0.08, womb_size=0.75, twig_mix=MIX))
    founders(h, round(per_km2 * KM2), seed=body)
    eaten, stock = np.zeros((N, N)), 0
    for t in range(12 * (SETTLE + READ)):
        m = h.step(p.food(h.month, h.standing))
        if t >= 12 * SETTLE:
            eaten += m.eaten[..., 3] / READ
            stock += h.n / (12 * READ)
    share = {k: (browse.split(eaten, offer, [c[t] for t in TREES])[wood]).mean(0) for k, c in (("s", browse.SCOTTISH), ("h", browse.HAINICH))}
    return body, per_km2, stock / KM2, eaten.sum() / offer.sum(), offer[wood].sum(-1).mean(), share["s"], share["h"]


if __name__ == "__main__":
    kind, bodies = sys.argv[1], [int(a) for a in sys.argv[2:]] or [0, 3, 8, 22]
    print("| let go | body | deer/km2 | share taken | " + " | ".join(f"{t}, {k}" for k in ("Scottish", "Hainich") for t in TREES) + " |")
    print("|" + "---|" * 12)
    with ProcessPoolExecutor(4) as pool:
        for b, d, n, s, o, sc, ha in pool.map(run, product([kind], bodies, (5, 10, 30))):
            print(f"| {d} | {b} | {n:.1f} | {s:.2f} | " + " | ".join(f"{x:.2f}" for x in (*sc, *ha)) + " |")
    print(f"{kind}: offered {o:.0f} kg/ha of wood a year")
