"""Month by month: numbers, weights, fat and the energy book of a herd."""
import sys
import numpy as np
from wights import Herd
from wights.engine import BOOK, CAUSES
from wights.standin import Square
from wights.start import founders
n, months = int(sys.argv[1]), int(sys.argv[2])
sq = Square(); h = Herd(sq.land, sq.standing(5), month=5); founders(h, n)
for _ in range(months):
    b0 = h.book.copy(); m0 = h.n
    f = sq.food(h.month, h.standing); r = h.step(f); b = (h.book - b0) / 1e6 / max(m0, 1) / 30
    y, k, fs, s = h.years, h.kg, h.fat_share, h.a["sex"]
    ad = lambda q: f"{k[q].mean():5.0f} {fs[q].mean():.2f}" if q.any() else "    -    -"
    why = np.bincount(r.deaths[:, 2], minlength=3)
    print(f"{r.month%12+1:2d} n{h.n:5d} b{r.births:4d} d{why} hind {ad((s==0)&(y>4))} milk {ad((s==0)&(y>4)&(h.a['calf']>=0))} stag {ad((s==1)&(y>5))} calf {ad(y<1)} yrl {ad((y>=1)&(y<2))}", " ".join(f"{q[:5]}{v:.1f}" for q, v in zip(BOOK, b)), "stock", (h.stock.sum(0) / 1e6 / 1e4).astype(int))
