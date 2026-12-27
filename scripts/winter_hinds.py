"""What hinds lose from November to spring on Rum's ground, against those shot there (Mitchell 1976), with what they eat, 1974 to 1978 (docs/predictions.md 93).
uv run --with "weald @ git+https://github.com/FergusFettes/weald@08528d6" python scripts/winter_hinds.py DRAW [field=value ...]"""

import json
import sys
from dataclasses import replace

import numpy as np

sys.path[:0] = ["checks", "scripts"]
from joint import build, draws, measured, tiree
from rum import BODY

from wights import Herd
from wights.start import founders
from wights.wealdplants import WealdPlants

draw = int(sys.argv[1])
more = {k: float(v) for k, v in (a.split("=") for a in sys.argv[2:])}
s, p = build(draws()[draw])
s = s._replace(**BODY["working"])
p = replace(p, **{k: more.pop(k) for k in list(more) if k in vars(p)})
p = measured(p) if p.worth else p
s = s._replace(**{k[:-2]: v * getattr(s, k[:-2]) if k.endswith("_x") else v for k, v in more.items() if k.endswith("_x")}, **{k: v for k, v in more.items() if not k.endswith("_x")})
sq = WealdPlants(5000.0, 100.0, draw % 5, p, tiree())
h = Herd(sq.land, sq.standing(5), draw % 5, 12 * 1974 + 5, s)
founders(h, 430, draw % 5, 88 / 206)
kind = sq.frac.argmax(-1).ravel()  # 0 greens, 1 heath, 2 wet
kg, fat, food, place, numbers, year = [], [], [], [], [], []
for t in range(12 * 5):
    m, a = h.month % 12, h.a
    f = (a["sex"] == 0) & (h.years >= 4) & (h.years < 11)
    if m == 10:  # with a calf at foot or without, as shot in November
        milk, yeld = a["ident"][f & (a["calf"] >= 0)], a["ident"][f & (a["calf"] < 0)]
    if m in (10, 1, 2, 4) and t > 4:
        kg.append((m, *(h.kg[np.isin(a["ident"], w)].mean() for w in (milk, yeld))))
        fat.append((m, *(h.fat_share[np.isin(a["ident"], w)].mean() for w in (milk, yeld))))
    if t > 2:
        for c in (a["calf"] >= 0, a["calf"] < 0):
            year.append((m, int(c[f].sum()), h.kg[f & c].sum(), h.fat_share[f & c].sum(), len(year) % 2))
    if m == 5:
        numbers.append(int(((a["sex"] == 0) & (h.years >= 1)).sum()))
    fd, w = sq.food(h.month, h.standing), (h.kg**0.75).sum()
    where = np.bincount(kind[a["cell"][(a["sex"] == 0) & (h.years >= 1)]], minlength=3)
    o = h.step(fd)
    e = o.eaten.sum((0, 1))
    if t > 4:
        food.append((m, *(e / e.sum()), e.sum() * 1000 / 30.4 / w, (o.eaten * fd.digest).sum() / e.sum()))
        place.append((m, *(where / max(where.sum(), 1))))
by = lambda rows, ms: np.nanmean([r[1:] for r in rows if r[0] in ms], 0)  # noqa: E731
months = {}
for q, name in enumerate(("milk", "yeld")):  # by the first of each month: deer, kg, fat share
    r = [[sum(v[j] for v in year if v[0] == m and v[4] == q) for j in (1, 2, 3)] for m in range(12)]
    months[name] = [[round(b / max(n, 1), 1) for n, b, _ in r], [round(100 * c / max(n, 1), 1) for n, _, c in r]]
eats = [[round(float(v), 2) for v in by(food, [m])[-2:]] for m in range(12)]
out = dict(months=months, eats=eats, draw=draw, more=more, kg_nov=by(kg, [10]), left={m: by(kg, [m]) / by(kg, [10]) for m in (1, 2, 4)}, fat_nov=by(fat, [10]), fat_may=by(fat, [4]),
           winter=by(food, [11, 0, 1, 2]), spring=by(food, [3, 4]), summer=by(food, [5, 6, 7]), greens=by(place, [0, 1, 2])[0], hinds=[*numbers, int(((h.a["sex"] == 0) & (h.years >= 1)).sum())])  # fmt: skip
print(json.dumps(out, default=lambda x: [round(float(v), 3) for v in x]))
