"""Deaths by sex, age class, month and cause, with the yearly rate of each class. Args: animals, years, warm-up years, then name=value for the species."""
import sys
import numpy as np
from wights import Herd, RED_DEER
from wights.standin import Square
from wights.start import founders
n, years, skip = map(int, sys.argv[1:4])
s = RED_DEER._replace(**{k: float(v) for k, v in (a.split("=") for a in sys.argv[4:])})
sq = Square(); h = Herd(sq.land, sq.standing(5), month=5, species=s); founders(h, n)
ages = np.zeros(20, int); edges = [0, 1, 2, 9, 40]; at = np.zeros((2, 4)); dead = np.zeros((2, 4, 3)); when = np.zeros((4, 12)); births = np.zeros(20); could = np.zeros(20); sizes = []
for t in range(12 * years):
    age0 = dict(zip(h.a["ident"], h.years)); r = h.step(sq.food(h.month, h.standing))
    if t < 12 * skip: continue
    y = h.years; c = np.digitize(y, edges) - 1
    np.add.at(at, (h.a["sex"], c), 1 / 12)
    d = r.deaths; np.add.at(ages, np.minimum(d[d[:, 5] == 0][:, 4] // 365, 19), 1); c = np.digitize(d[:, 4] / 365, edges) - 1
    np.add.at(dead, (d[:, 5], c, d[:, 2]), 1); np.add.at(when, (c, r.month % 12), 1)
    if r.month % 12 == 5:
        f = h.a["sex"] == 0; np.add.at(could, np.minimum(y[f].round().astype(int), 19), 1); sizes.append(h.n)
        q = h.a["calf"][f] >= 0; np.add.at(births, np.minimum(y[f].round().astype(int), 19)[q], 1)
print('hind deaths by age', ages.tolist()); print('numbers each June', sizes)
for x in (0, 1): print("FM"[x], "a year, calf yearling prime old:", np.round(dead[x].sum(1) / np.maximum(at[x], 1), 3), "causes", dead[x].astype(int).tolist())
print("by month", when.astype(int).tolist()); print("hinds with a calf in June, by age 1..", np.round(births / np.maximum(could, 1), 2)[1:16])
