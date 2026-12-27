"""What hinds and their herd eat by plant and month where few, and what stands (docs/predictions.md 117): uv run --with "weald @ git+https://github.com/FergusFettes/weald@08528d6" python scripts/midwinter_food.py BODY; writes out/jan116_BODY.npz"""

import sys

sys.path[:0] = ["scripts", "checks"]
import numpy as np
from dataclasses import replace
from joint import build, draws, winter
from rum import BODY
from wights import Herd
from wights.start import founders
from wights.wealdplants import WealdPlants

b = int(sys.argv[1])
s, p = winter(*build(draws()[b]))
s = s._replace(**BODY["working"])._replace(
    frail=0.47 * s.frail, grow=0.75 * s.grow, grow_m=0.52
)
sq = WealdPlants(5000.0, 100.0, b % 5, replace(p, stand=1.0, thick=1.0))
h = Herd(sq.land, sq.standing(5), b % 5, 5, s)
founders(h, 60, b % 5, 0.55)
E = np.zeros((12, 4))
D = np.zeros(12)
M = np.zeros(12)
L = np.zeros((12, 4))
St = np.zeros((12, 2, 4))
dg = np.zeros((12, 2, 4))
n = np.zeros(12)

for t in range(72):
    m = h.month % 12
    f = sq.food(h.month, h.standing)
    st = h.standing.reshape(-1, 4)
    d = np.broadcast_to(f.digest, h.standing.shape).reshape(-1, 4)
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m]
    met = (h.kg**0.75).sum() * days
    o = h.step(f)
    if t < 24:
        continue
    e = o.eaten.reshape(-1, 4)
    green = st[:, 2] < 100
    E[m] += e.sum(0)
    D[m] += (e * d).sum()
    M[m] += met
    n[m] += 1
    for i, c in enumerate((green, ~green)):
        St[m, i] += st[c].mean(0)
        dg[m, i] += d[c].mean(0)
np.savez(
    f"out/jan116_{b}.npz",
    E=E,
    D=D,
    M=M,
    St=St / n[:, None, None],
    dg=dg / n[:, None, None],
    green=green.mean(),
)
