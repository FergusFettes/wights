"""The same herd held by lot over all ages and by shooting hinds and stags each to a number (docs/predictions.md 122): uv run python scripts/shooting.py SEED"""

import sys

import numpy as np

from wights import RED_DEER, Herd, hold, shoot
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import Supply
from wights.start import founders

BODY = dict(breed=1.0, build=0.08, womb_size=0.75)
ARMS = {"by lot, 5": None, "2 and 2, prime 3": (2, 2, 3.0), "2 and 2, prime 1": (2, 2, 1.0), "3 and 1, prime 3": (3, 1, 3.0)}
WHAT = ("deer per km2, year round", "hinds over 1, December", "stags over 1, December", "twig per deer, kg a year", "shot per km2 a year", "of them calves", "hinds", "stags", "stags over 5 standing, share", "milk hinds calving", "dead unshot, share a year")
FIRST, LAST = 10, 25


def one(arm, seed, n=20):
    p = Pasture(Land(250.0, np.zeros((n, n)), np.ones((n, n), bool)), 0.34, 0.33, 0.33, seed=seed, supply=Supply())
    p.lay(np.random.default_rng([seed, 8]).uniform(0.2, 0.8, (n, n)))
    h = Herd(p.land, p.standing(0), seed, species=RED_DEER._replace(**BODY))
    founders(h, 150, seed=seed)
    km2, rule = n * n * 0.0625, ARMS[arm]
    there, twig, shot, stood, died, milk = [], 0.0, np.zeros(3), [], 0, [0, 0]
    dams = np.empty(0, int)
    for t in range(12 * LAST):
        y, m = divmod(t, 12)
        a, years, on = h.a, h.years, y >= FIRST
        if m == 7 and on and len(dams):
            here = np.isin(dams, a["ident"])
            milk[0] += here.sum()
            milk[1] += np.isin(dams, a["dam"][years < 0.25]).sum()
        kind = dict(zip(a["ident"], np.where(years < 1, 0, 1 + a["sex"])))
        gone = []
        if rule is None and m == 10:
            gone = hold(h, 5)
        if rule and m == 9:
            gone = shoot(h, stags=rule[1], prime=rule[2])
        if rule and m == 11:
            gone = shoot(h, hinds=rule[0])
        if on:
            for i in gone:
                shot[kind[i]] += 1
        a, years = h.a, h.years
        if m == 11:
            dams = a["ident"][(a["sex"] == 0) & (a["calf"] >= 0)]
            if on:
                s = (a["sex"] == 1) & (years >= 1)
                stood.append([((a["sex"] == 0) & (years >= 1)).sum(), s.sum(), (s & (years >= 5)).sum()])
        f = p.food(h.month, h.standing)
        did = h.step(f)
        if on:
            there.append(h.n)
            died += len(did.deaths)
            twig += did.eaten[..., f.twig].sum()
    span, stood = LAST - FIRST, np.array(stood, float).mean(0)
    deer = np.mean(there)
    return [deer / km2, stood[0] / km2, stood[1] / km2, twig / span / deer, shot.sum() / span / km2, *(shot / max(shot.sum(), 1)), stood[2] / stood[1], milk[1] / max(milk[0], 1), died / span / deer]


if __name__ == "__main__":
    seed = int(sys.argv[1])
    got = [one(a, seed) for a in ARMS]
    np.save(f"out/shooting_{seed}.npy", got)
    for k, w in enumerate(WHAT):
        print(f"{w:32s}", *(f"{g[k]:8.2f}" for g in got))
