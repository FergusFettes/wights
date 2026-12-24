"""Month by month: food standing, what a deer gets, and who dies."""
import sys

import numpy as np

from wights import Herd
from wights.standin import Square
from wights.start import founders

n, months = int(sys.argv[1]), int(sys.argv[2])
sq = Square(); h = Herd(sq.land, sq.standing(5), 0, 5); founders(h, n)
c = sq.cover
print("mon   n  air | grass kg/ha green dead | heath green heather | age | MJ/kg.75 in keep cold | diet g d h | hind kg fat | dead hinds, calves; cells on grassland used most: share of days on top 5%")
for t in range(months):
    m = h.month % 12
    s = h.standing; on = lambda k, g: (s[..., k] * c[..., g]).sum() / (c[..., g] ** 1).sum()
    row = [on(0, 0), on(1, 0), on(0, 1), on(2, 1)]
    f = sq.food(h.month, s); b0 = h.book.copy(); w = (h.kg ** .75).sum() * 30.4
    r = h.step(f); b = (h.book - b0) / 1e6 / w
    e = r.eaten.sum((0, 1)); q = (h.a["sex"] == 0) & (h.years > 2); d = r.deaths
    p = np.sort(r.presence.ravel())[::-1]
    print(f"{m+1:3d} {h.n:5d} {f.air:4.1f} | {row[0]:5.0f} {row[1]:5.0f} | {row[2]:5.0f} {row[3]:5.0f} | {sq.age[c[...,0]>.9].mean():5.0f} dig {f.digest[c[...,0]>.9][:,0].mean():.2f} | {b[0]:.2f} {b[1]:.2f} {b[2]:.2f} | {e[0]/e.sum():.2f} {e[1]/e.sum():.2f} {e[2]/e.sum():.2f} | {h.kg[q].mean():.0f} {h.fat_share[q].mean():.3f} | {((d[:,5]==0)&(d[:,4]>730)).sum()} {(d[:,4]<365).sum()} | {p[:500].sum()/p.sum():.2f}")
