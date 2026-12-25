"""How fast a thinned herd grows back on the standing places: a fifth of the settled herd, nothing taken, 12 years. scripts/arena.sh scripts/few_arena.py PLACE SEED ..."""

import sys

import numpy as np

from wights.arena import arena

for seed in map(int, sys.argv[2:]):
    a = arena(sys.argv[1], "high", seed)
    a.herd.reorder(np.flatnonzero(np.random.default_rng([seed, 5]).random(a.herd.n) < 0.2))
    h, rows, dead, hinds, calves = a.herd, [], np.zeros(3), 0, 0
    for _ in range(12):
        for m in range(12):
            if m == 10:
                y, f = h.years, h.a["sex"] == 0
                stood = np.array([(y < 1).sum(), ((y >= 1) & (y < 10)).sum(), (y >= 10).sum()])
                hinds, calves = hinds + (f & (y >= 3)).sum(), calves + (y < 1).sum()
                rows.append((h.n, *stood))
            age = a.month().deaths[:, 4] / 365
            dead += [(age < 1).sum(), ((age >= 1) & (age < 10)).sum(), (age >= 10).sum()]
    r = np.array(rows, float)
    grow = np.exp(np.polyfit(np.arange(12), np.log(r[:, 0]), 1)[0]) - 1
    print(f"{sys.argv[1]} {seed}: {r[0, 0]:.0f} to {r[-1, 0]:.0f} deer on {a.km2:.0f} km2, grows {100 * grow:+.0f} % a year; dead a year: calves {100 * dead[0] / (r[:, 1].sum() + dead[0]):.0f} % of those born alive or so, prime {100 * dead[1] / r[:, 2].sum():.0f} %, old {100 * dead[2] / r[:, 3].sum():.0f} %; calves in November to a hind of three {calves / hinds:.2f}", flush=True)
