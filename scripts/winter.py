"""Green left and winter diet, with the herd held fixed: grown hinds put back to 76 kg and 10% fat each month."""
import sys

import numpy as np

from wights import RED_DEER, Herd
from wights.standin import Square, Supply

PLACES = {"hill": (0.05, 0.65, 0.20, 0.10), "square": (0.15, 0.45, 0.30, 0.10)}


def fixed(cover, per_km2, species=RED_DEER, years=3, seed=0, **supply):
    sq = Square(5000.0, seed=seed, supply=Supply(cover=cover, **supply))
    h = Herd(sq.land, sq.standing(5), seed, 5, species._replace(accident_f=0.0, hunger=0.0, drift=0.0))
    n, rng = int(per_km2 * 25), np.random.default_rng(seed)
    h.add(np.zeros(n, int), 6 * 365, 76.0, 0.10, rng.random(n) * 5000, rng.random(n) * 5000)
    lean, fat = h.a["lean"].copy(), h.a["fat"].copy()
    pure = [sq.cover[..., g] > 0.99 for g in range(4)]
    green, ate, days, energy = np.zeros((12, 4)), np.zeros((12, 4)), np.zeros((12, 4)), np.zeros((12, 2))
    for t in range(12 * years):
        h.a["lean"], h.a["fat"], h.a["frame"], h.a["born"] = lean.copy(), fat.copy(), lean.copy(), h.a["born"] + (30 if t else 0)
        b, m = h.book.copy(), h.month % 12
        if t >= 12 * (years - 1):
            green[m] = [h.standing[..., 0][p].mean() if p.any() else np.nan for p in pure]
        o = h.step(sq.food(h.month, h.standing))
        assert h.n == n
        if t >= 12 * (years - 1):
            ate[m], days[m] = o.eaten.sum((0, 1)), (o.presence[..., None] * sq.cover).sum((0, 1))
            energy[m] = (h.book - b)[:2] / 1e6 / (n * 76**0.75 * 30.4)
    return green, ate, days, energy


if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True, linewidth=180)
    who = {"base": ({}, {}), "A mire": ({}, dict(mire=True)), "B early": (dict(early=1.0), {}), "A+B": (dict(early=1.0), dict(mire=True))}
    print("place deer/km2 rule | green kg/ha: greens Nov, Feb, Apr; wet Nov, Dec, Feb, Apr | winter diet green dead heather browse; summer heather | days on grassland winter, summer | MJ eaten/kg.75 in Jan, Mar")
    for place in sys.argv[1:] or PLACES:
        for d in (5, 10, 20):
            for name, (s, p) in who.items():
                g, a, y, e = fixed(PLACES[place], d, RED_DEER._replace(**s), **p)
                share = lambda x, m: x[m].sum(0) / x[m].sum()
                w, u = [11, 0, 1, 2], [5, 6, 7]
                print(f"{place:6s} {d:2d} {name:8s} | {g[10,0]:5.0f}{g[1,0]:5.0f}{g[3,0]:5.0f} ;{g[10,2]:5.0f}{g[11,2]:5.0f}{g[1,2]:5.0f}{g[3,2]:5.0f} | {share(a,w)} {share(a,u)[2]:.2f} | {share(y,w)[0]:.2f} {share(y,u)[0]:.2f} | {e[0,0]:.2f} {e[2,0]:.2f}")
