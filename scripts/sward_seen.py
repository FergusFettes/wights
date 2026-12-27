"""What a herd on Rum's ground stands on and eats, by month: grass per ha of the whole cell, as the biting rule sees it, against grass per ha of the greens in it (docs/predictions.md 83).
uv run --with "weald @ git+https://github.com/FergusFettes/weald@08528d6" python scripts/sward_seen.py DRAW [YEARS]"""

import sys

import numpy as np

sys.path.insert(0, "checks")
from joint import build, draws, tiree
from rum import BODY

from wights import Herd
from wights.start import founders
from wights.wealdplants import WealdPlants

draw, years = int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 4
s, p = build(draws()[draw])
s = s._replace(**BODY["working"])
sq = WealdPlants(5000.0, 100.0, draw % 5, p, tiree())
h = Herd(sq.land, sq.standing(5), draw % 5, 12 * 1974 + 5, s)
founders(h, 430, draw % 5, 88 / 206)
green = sq.frac[..., 0]
print(f"draw {draw}: greens are {green.mean():.2f} of the ground; share of a cell, tenths {np.round(np.quantile(green, [0.1, 0.5, 0.9]), 2)}; bite {s.bite:.0f}, full {s.full:.0f}")
print("| month | green grass kg/ha of cell, where deer are | the same on the greens alone | bite allowed, of a full day, by cell | by green | share of the eaten that is green grass | eaten, g dry a kg^0.75 a day |\n" + "|---" * 7 + "|")
rows = []
for t in range(12 * years):
    m = h.month % 12
    f = sq.food(h.month, h.standing)
    of_green = np.asarray(sq.state["gl_live"])[..., 0, sq.k[0]]
    cell = h.standing[..., 0]
    w = (h.kg**0.75).sum()
    o = h.step(f)
    at = o.presence / o.presence.sum()
    rule = lambda x: np.clip((x - s.leave) / (s.full - s.leave), 0, 1)  # noqa: E731
    rows.append((m, (at * cell).sum(), (at * of_green).sum(), (at * rule(cell)).sum(), (at * rule(of_green)).sum(), o.eaten[..., 0].sum() / o.eaten.sum(), o.eaten.sum() * 1000 / 30.4 / w))
r = np.array(rows)
for m in range(12):
    v = r[r[:, 0] == m].mean(0)
    print(f"| {m + 1} | {v[1]:.0f} | {v[2]:.0f} | {v[3]:.2f} | {v[4]:.2f} | {v[5]:.2f} | {v[6]:.0f} |")
