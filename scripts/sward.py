"""Grass standing by month on weald's plants with one deer, by ground, kg/ha of that ground, beside a measured Nardus hill (Holland 2001, table 5.7). scripts/sward.py DRAW..."""

import sys

import numpy as np
from joint import build, draws

from wights import Herd
from wights.start import founders
from wights.wealdplants import WealdPlants

for i in map(int, sys.argv[1:]):
    s, p = build(draws()[i])
    sq = WealdPlants(1500.0, 100.0, i % 5, p)
    sq.much = lambda y: 1.0
    h = Herd(sq.land, sq.standing(5), 0, 5, s)
    founders(h, 1, 0)
    g, dw, _, w = sq.k
    rows, grown = {}, np.zeros(3)
    share = sq.frac.reshape(-1, 3)
    for t in range(24):
        f = sq.food(h.month, h.standing)
        if t >= 12:
            mean = lambda v: (v.reshape(-1, 3) * share).sum(0) / np.maximum(share.sum(0), 1e-9)  # noqa: E731, B023
            a, b, c = (np.asarray(sq.state[k]) if k in sq.state else None for k in ("gl_live", "gl_dead", "none"))
            rows[h.month % 12] = [mean(a[..., g] + a[..., w]), mean(b[..., g] + b[..., w]), mean(a[..., dw])]
            grown += mean(np.asarray(sq.table["growth"])[..., g] + np.asarray(sq.table["growth"])[..., w])
        h.step(f)
    print(f"draw {i}: grass grown in a year on greens, heath, wet: {grown.round()}")
    for m in (0, 3, 5, 7, 9, 11):
        l, d, he = rows[m]
        print(f"  end of month {m + 1:2d}: live grass {l.round()}  dead {d.round()}  heather {he.round()}")
print("measured, sheep on Nardus: live 3700 at most in August, 750 at least in April; dead 5410 in April, 1530 in September; yearly mean live 1690, of it grasses but Nardus 710; dead 3490")
