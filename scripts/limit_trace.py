"""What stands, what is eaten and how fat hinds are before the heavy losses of a herd left alone, ground and winter of scripts/limit.py (docs/predictions.md 95). uv run python scripts/limit_trace.py DRAW SEED YEARS [field=value ...]"""

import sys

import numpy as np
from crash_rate import KM2, WORK, N
from joint import build, draws, measured

from wights import Herd
from wights.herd import Land
from wights.pasture import Pasture
from wights.start import founders
from dataclasses import replace

d, seed, years = map(int, sys.argv[1:4])
more = {k: float(v) for k, v in (a.split("=") for a in sys.argv[4:])}
s, supply = build(draws()[d])
s = s._replace(**WORK, **(dict(one_day=1, sward=3.0, sward_june=8.0, heath_days=1.0, keep_least=0.30, keep_winter=0.9 * s.keep_winter) | {k: v for k, v in more.items() if k in s._fields}))
supply = replace(measured(supply), chill=0.0, **{k: v for k, v in more.items() if k not in s._fields})
p = Pasture(Land(250.0, np.zeros((N, N)), np.ones((N, N), bool)), 0.34, 0.33, 0.33, seed=seed, supply=supply)
p.lay(np.random.default_rng([seed, 8]).uniform(0.2, 0.8, (N, N)))
h = Herd(p.land, p.standing(0), seed, species=s)
founders(h, 100, seed=seed)
print("year growth | deer/km2 Nov | Nov kg/ha live dead heather | Mar live dead heather | hinds' fat Nov Mar | winter g digest | share live dead heather browse | dead by May")
ate, row = [], None
for t in range(12 * years):
    m, a = t % 12, h.a
    f = (a["sex"] == 0) & (h.years >= 3) & (h.years < 9)
    if m == 10:
        n, nov, fat, ate = h.n, h.standing.mean((0, 1)), h.fat_share[f].mean() if f.any() else 0, []
    if m == 2 and t > 12:
        mar, thin = h.standing.mean((0, 1)), h.fat_share[f].mean() if f.any() else 0
    fd, w = p.food(h.month, h.standing), (h.kg**0.75).sum()
    if m == 4 and t > 12:
        e = np.sum([x[0] for x in ate], 0)
        print(f"{t // 12:3d} {p.much(t // 12 - 1):.2f} | {n / KM2:5.1f} | " + " ".join(f"{v:5.0f}" for v in nov[:3]) + " | " + " ".join(f"{v:5.0f}" for v in mar[:3]) + f" | {fat:.3f} {thin:.3f} | {np.mean([x[1] for x in ate]):.0f} {np.mean([x[2] for x in ate]):.2f} | " + " ".join(f"{v:.2f}" for v in e / max(e.sum(), 1e-9)) + f" | {1 - np.isin(who, a['ident']).mean():.2f}")
    if m == 10:
        who = a["ident"].copy()
    o = h.step(fd)
    e = o.eaten.sum((0, 1))
    ate.append((e, e.sum() * 1000 / 30.4 / max(w, 1), (o.eaten * fd.digest).sum() / max(e.sum(), 1e-9)))
