"""Diet tests on weald's ground layer. uv run --with <weald checkout> python scripts/weald_diet.py fixed|living|leaf hill|square"""
import sys
import time

import numpy as np
from winter import PLACES

from wights import RED_DEER, Herd
from wights.standin import Supply
from wights.start import founders
from wights.wealdground import WealdSquare

share = lambda x, m: x[m].sum(0) / x[m].sum()
W, S = [11, 0, 1, 2], [5, 6, 7]


def fixed(cover, per_km2, years=3, side=3000.0, **kw):
    sq = WealdSquare(side, supply=Supply(cover=cover), **kw)
    h = Herd(sq.land, sq.standing(5), 0, 5, RED_DEER._replace(accident_f=0.0, hunger=0.0, drift=0.0))
    n, rng = int(per_km2 * side**2 / 1e6), np.random.default_rng(0)
    h.add(np.zeros(n, int), 6 * 365, 76.0, 0.10, rng.random(n) * side, rng.random(n) * side)
    lean, fat = h.a["lean"].copy(), h.a["fat"].copy()
    pure = [sq.cover[..., g] > 0.99 for g in range(4)]
    stand, ate, days, mj = np.full((12, 4, 4), np.nan), np.zeros((12, 4)), np.zeros((12, 4)), np.zeros(12)
    for t in range(12 * years):
        h.a["lean"], h.a["fat"], h.a["frame"], h.a["born"] = lean.copy(), fat.copy(), lean.copy(), h.a["born"] + (30 if t else 0)
        m, b = h.month % 12, h.book[0]
        for g in range(4):
            if pure[g].any():
                stand[m, g] = h.standing[pure[g]].mean(0)
        o = h.step(sq.food(h.month, h.standing))
        ate[m], days[m], mj[m] = o.eaten.sum((0, 1)), (o.presence[..., None] * sq.cover).sum((0, 1)), (h.book[0] - b) / 1e6 / (n * 76**0.75 * 30.4)
    return stand, ate, days, mj


def living(cover, n=600, years=20, side=5000.0, seed=0, **kw):
    sq = WealdSquare(side, seed=seed, supply=Supply(cover=cover), **kw)
    h = Herd(sq.land, sq.standing(5), seed, 5)
    founders(h, n, seed)
    ate, days, count = np.zeros((12, 4)), np.zeros((12, 4)), []
    for t in range(12 * years):
        if t % 12 == 0:
            count.append(int((h.years > 0.9).sum()))
        o = h.step(sq.food(h.month, h.standing))
        if t >= 60:
            ate[o.month % 12] += o.eaten.sum((0, 1))
            days[o.month % 12] += (o.presence[..., None] * sq.cover).sum((0, 1))
        if h.n == 0:
            break
    return ate, days, count


if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True, linewidth=170)
    grounds = [("all", {}), ("none", dict(bracken=False)), ("30 y", dict(age=30)), ("100 y", dict(age=100))]
    place, t0 = sys.argv[2], time.time()
    if sys.argv[1] == "fixed":
        print("place, bracken, deer/km2 | grass kg/ha: greens Nov Feb Apr, heath Nov Apr; heather on heath Nov Apr; wet grass on wet Nov Feb | winter diet grass dead heather wet; summer heather | days on greens winter summer | MJ Jan")
        for name, kw in grounds:
            for d in (10, 20):
                s, a, y, e = fixed(PLACES[place], d, **kw)
                print(f"{place:6s} {name:5s} {d:2d} | {s[10,0,0]:5.0f}{s[1,0,0]:5.0f}{s[3,0,0]:5.0f} {s[10,1,0]:5.0f}{s[3,1,0]:5.0f} ;{s[10,1,2]:5.0f}{s[3,1,2]:5.0f} ;{s[10,2,3]:5.0f}{s[1,2,3]:5.0f} | {share(a,W)} {share(a,S)[2]:.2f} | {share(y,W)[0]:.2f} {share(y,S)[0]:.2f} | {e[0]:.2f} | {time.time()-t0:.0f} s", flush=True)
    elif sys.argv[1] == "leaf":  # heather's leaf area as measured, docs/predictions.md 22
        for x in (1, 1.75, 2.9):
            s, a, y, e = fixed(PLACES[place], 10, bracken=False, traits={"sla": lambda v, x=x: v * np.array([1, x, 1, 1])})
            print(f"{place} heather leaf x{x}: layers in Nov {s[10,1,2]*6*x/1e4:.1f}, grass on heath Nov {s[10,1,0]:.0f} | winter diet grass dead heather wet {share(a, W)} | MJ Jan {e[0]:.2f}", flush=True)
    else:
        for name, kw in grounds:
            a, y, c = living(PLACES[place], **kw)
            print(f"{place:6s} bracken {name:5s} winter diet {share(a,W)} summer heather {share(a,S)[2]:.2f} days on greens {share(y,W)[0]:.2f} {share(y,S)[0]:.2f} deer {c} {time.time()-t0:.0f} s", flush=True)
