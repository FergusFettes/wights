"""How far our hinds' days fall from the middle of their month, as scripts/norway_home.py counts it (docs/predictions.md 53). Rum's hill on weald's plants, breed=1.
scripts/our_home.py DRAW...     A day's place is where the month stands when stopped after that day, growth and loss cut to match."""

import copy
import sys
from dataclasses import replace

import numpy as np
from joint import build, draws, tiree

import wights.herd as wh
from wights import Herd
from wights.standin import AIR
from wights.start import founders
from wights.wealdplants import WealdPlants

if __name__ == "__main__":
    D, w, days = draws(), tiree(), tuple(wh.MONTH_DAYS)
    w |= {(1986, m): AIR[m] for m in range(12)}
    for i in map(int, sys.argv[1:]):
        s, p = build(D[i])
        sq = WealdPlants(5000.0, 100.0, i % 5, p, w)
        h = Herd(sq.land, sq.standing(5), i % 5, 12 * 1974 + 5, s._replace(breed=1.0))
        founders(h, 430, i % 5, 88 / 206)
        for _ in range(24):
            m = h.month % 12
            food = sq.food(h.month, h.standing)
            if h.month >= 12 * 1975 + 5 and m in (0, 3, 6, 9):
                who = np.sort(h.a["ident"][(h.a["sex"] == 0) & (h.years >= 2)])
                at = np.full((len(who), days[m]), -1)
                for d in range(1, days[m] + 1):
                    c, part = copy.deepcopy(h), d / days[m]
                    wh.MONTH_DAYS = [d if k == m else v for k, v in enumerate(days)]
                    c.step(replace(food, growth=np.asarray(food.growth) * part, loss=1 - (1 - np.asarray(food.loss)) ** part))
                    j = np.searchsorted(who, c.a["ident"]).clip(max=len(who) - 1)
                    ok = who[j] == c.a["ident"]
                    at[j[ok], d - 1] = c.a["cell"][ok]
                wh.MONTH_DAYS = days
                at = at[(at >= 0).all(1)]
                x, y = at % 50 * 100.0, at // 50 * 100.0
                r = np.quantile(np.hypot(x - np.median(x, 1)[:, None], y - np.median(y, 1)[:, None]), (0.25, 0.5, 0.75, 0.9), axis=1)
                print(f"draw {i:2d} month {m + 1:2d}: {len(at)} hinds, a quarter, half, three quarters, nine in ten within {np.median(r, 1).round().astype(int)}; half within, by animal 10 to 90 %: {np.quantile(r[1], (0.1, 0.9)).round().astype(int)}", flush=True)
            h.step(food)
