"""The control for any change to the deer: Arran with its trees and without, a flock on it, and few deer let loose (docs/predictions.md 130).
scripts/arena.sh scripts/bare_ground.py sheep|deer SEED"""

import sys

import numpy as np
from wights.arena import KINDS, Arena
from wights.flock import graze
from wights.herd import Herd, MONTH_DAYS
from wights.standin import Supply
from wights.start import founders

what, seed = sys.argv[1], int(sys.argv[2])


def ground(trees, body=None, thick=0):
    a = Arena("arran", seed, wood=False, body=body, supply=Supply(thick=float(thick)))
    if not trees:
        shade, young = a.wood.shade, a.wood.young
        a.wood.shade = lambda: tuple(np.full_like(v, x) for v, x in zip(shade(), (1.0, 0.0)))
        a.wood.young = lambda: (np.zeros_like(young()[0]), *young()[1:])
    a.greet()
    a.plants.settled()
    a.herd = Herd(a.plants.land, a.plants.standing(), seed, species=a.body)
    return a


if what == "sheep":
    for trees in (True, False):
        for ewes in (0, 50, 100, 150):
            a = ground(trees)
            h, p = a.herd, a.plants
            st, short, mj, eat, grew = np.zeros((12, 4)), np.zeros(12), np.zeros(12), np.zeros((12, 3)), 0.0
            Y = 8
            for y in range(Y):
                for m in range(12):
                    late = y >= Y - 3
                    if late:
                        s = h.standing[a.dry].mean(0)
                        st[m] += np.array([s[0] + s[3], s[1], s[2], (h.standing[a.dry][:, [0, 1, 3]].sum(-1) < 100).mean()]) / 3
                    g = graze(h, float(ewes), names=KINDS) if ewes else None
                    f = p.food(h.month, h.standing)
                    h.step(f)
                    if late:
                        grew += (f.growth[a.dry][:, [0, 3]].sum(-1)).mean() / 3
                    if ewes and late:
                        n = ewes * a.km2 * MONTH_DAYS[m]
                        short[m] += g.short / (g.short + g.eaten.sum()) / 3
                        mj[m] += (g.eaten * np.broadcast_to(f.digest, g.eaten.shape)).sum() * 0.93 * 15.7 / n / 3
                        eat[m] += np.array([g.eaten[..., [0, 3]].sum(), g.eaten[..., 1].sum(), g.eaten[..., 2].sum()]) / g.eaten.sum() / 3
            print(
                f"trees {trees} ewes {ewes}/km2: grass grown {grew:.0f} kg/ha/yr; live by month {st[:, 0].round().astype(int).tolist()} dead {st[:, 1].round().astype(int).tolist()} heather Jan {st[0, 2]:.0f}; cells under 100 kg grass Jan {st[0, 3]:.2f} Jul {st[6, 3]:.2f}"
            )
            if ewes:
                print(f"    short of food by month {short.round(2).tolist()}; MJ a ewe a day {mj.round(1).tolist()}; Feb diet live/dead/heather {eat[1].round(2).tolist()}", flush=True)
else:
    T = dict(one_day=1, thin=1)
    for trees, name, body, thick in ((False, "today's rule", None, 0), (False, "elk's curve", T, 1), (True, "today's rule", None, 0), (True, "elk's curve", T, 1)):
        a = ground(trees, body, thick)
        h = a.herd
        founders(h, round(0.9 * a.km2), seed=seed)
        n, live, before, fat = [], [0, 0], None, []
        for y in range(15):
            for m in range(12):
                if m == 10:
                    if before is not None and y > 3:
                        live[0] += len(before)
                        live[1] += np.isin(before, h.a["ident"]).sum()
                    before = h.a["ident"][(h.a["sex"] == 0) & (h.years >= 2) & (h.years < 9)]
                    n.append(h.n)
                a.month()
                if y >= 3 and h.n:
                    fat.append(100 * h.fat_share.mean())
        g = np.exp(np.polyfit(range(11), np.log(np.maximum(n[4:], 1)), 1)[0]) - 1
        print(f"seed {seed} trees {trees} {name}: deer {n[::3]}, growth {g:+.3f}, prime hinds {live[1] / max(live[0], 1):.3f}, leanest fat {min(fat) if fat else 0:.1f}", flush=True)
