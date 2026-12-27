"""Rum, January to March: what stands, where hinds are, what the herd eats and what that is worth, against Gordon 1989 (docs/predictions.md 86).
uv run --with "weald @ git+https://github.com/FergusFettes/weald@08528d6" python scripts/winter_table.py DRAW YEARS [field=value ...]"""

import sys

import numpy as np

sys.path.insert(0, "checks")
from joint import build, draws, tiree
from rum import BODY

from wights import Herd
from wights.start import founders
from wights.wealdplants import WealdPlants

draw, years = int(sys.argv[1]), int(sys.argv[2])
more = {k: float(v) for k, v in (a.split("=") for a in sys.argv[3:])}
s, p = build(draws()[draw])
s = s._replace(**BODY["working"] | more)
sq = WealdPlants(5000.0, 100.0, draw % 5, p, tiree())
h = Herd(sq.land, sq.standing(5), draw % 5, 12 * 1974 + 5, s)
founders(h, 430, draw % 5, 88 / 206)
kind = sq.frac.argmax(-1)  # 0 greens, 1 heath, 2 wet
rows = []
for t in range(12 * years):
    m = h.month % 12
    f, st = sq.food(h.month, h.standing), h.standing.copy()
    w, n0 = (h.kg**0.75).sum(), h.n
    hinds = (h.a["sex"] == 0) & (h.years >= 1)
    at = np.bincount(kind.ravel()[h.a["cell"][hinds]], minlength=3) / hinds.sum()
    o = h.step(f)
    e = o.eaten.sum((0, 1))
    if m in (0, 1, 2):
        rows.append([*(st[kind == k][:, j].mean() for k in (0, 1, 2) for j in (0, 1, 2, 3)), *at, *(e / e.sum()), e.sum() * 1000 / 30.4 / w, (o.eaten * f.digest).sum() / e.sum(), *((o.eaten[..., j] * f.digest[..., j]).sum() / max(o.eaten[..., j].sum(), 1e-9) for j in range(4)), 1 - h.n / n0])
r = np.nanmean(rows, 0)
names = ("grass", "dead", "heather", "wet grass")
print(f"draw {draw} {more}; ground {np.round([(kind == k).mean() for k in range(3)], 2)} greens, heath, wet")
for k, g in enumerate(("greens", "heath", "wet")):
    print(f"  {g}: " + ", ".join(f"{a} {v:.0f}" for a, v in zip(names, r[4 * k : 4 * k + 4])) + f" kg/ha; hinds there {r[12 + k]:.2f}")
print("  eaten: " + ", ".join(f"{a} {v:.2f}" for a, v in zip(names, r[15:19])) + f"; {r[19]:.0f} g dry a kg^0.75 a day, digestible {r[20]:.2f} (" + ", ".join(f"{a} {v:.2f}" for a, v in zip(names, r[21:25])) + f"); dead a month {r[25]:.3f}; herd at the end {h.n}")
