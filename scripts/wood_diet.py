"""What deer eat in a wood by season, share of dry weight, against the diets dealt to build on (docs/predictions.md 68). Usage: [WINTER=1] wood_diet.py [out.npy MIX,MIX.. BODY,BODY..]; WINTER=1: the deer of 97; SUPPLY={"stand": 1}, SPECIES={"sward": 10}: fields of the supply and the deer"""

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from joint import build, draws, winter

from wights import Herd
from wights.herd import Land
from wights.pasture import Pasture
from wights.start import founders

N = 30
SEASONS = {"winter": (11, 0, 1), "spring": (2, 3, 4), "summer": (5, 6, 7), "autumn": (8, 9, 10)}
POLAND = (0.53, 0.54, 0.38, 0.22)  # trees and shrubs, share of bites (Dzieciolowski 1967, table 6)
VELUWE = (0.075, 0.125, 0.165, 0.09)  # pine and broadleaved, volume in the rumen, 1987 to 1992, his five seasons laid on four (Groot Bruinderink & Hazebroek 1995, secondhand)
JUTLAND = (0.13, 0.16, 0.09, 0.05)  # the same, Ho Bugt (Jensen 1968, secondhand)


def diet(*a, **k):
    """Share of each food by season, (4, 4), and deer per km2: months() summed."""
    ate, n = months(*a, **k)
    s = np.array([ate[list(m)].sum(0) for m in SEASONS.values()])
    return s / s.sum(1, keepdims=True), n


def months(body, floor, browse, heath=0.2, crowns=0.8, per_km2=5, mix=1.0, half=5.0, years=(0, 2), snow=lambda month: (), seed=None):
    """Each food eaten by month, (12, 4), in a wood all alike: floor and browse in kg/ha of wood a year, the rest of it heath and grassland. snow: cm by day of a month from 0."""
    seed = body if seed is None else seed
    s, supply = winter(*build(draws()[body])) if os.environ.get("WINTER") else build(draws()[body])
    supply = supply.__class__(**(vars(supply) | {"wood": (floor, browse)} | json.loads(os.environ.get("SUPPLY", "{}"))))
    land = Land(100.0, np.zeros((N, N)), np.ones((N, N), bool))
    p = Pasture(land, 1 - heath, heath, 0.0, seed=seed, supply=supply)
    p.open[...] = (0.0, 1.0, 0.0)
    p.lay(np.full((N, N), crowns))
    h = Herd(land, p.standing(0), seed, species=s._replace(breed=1.0, build=0.08, womb_size=0.75, twig_mix=mix, twig_half=half)._replace(**json.loads(os.environ.get("SPECIES", "{}"))))
    founders(h, round(per_km2 * 9), seed=seed)
    ate = np.zeros((12, 4))
    for t in range(12 * sum(years)):
        m = h.step(replace(p.food(h.month, h.standing), snow=snow(t)))
        if t >= 12 * years[0]:
            ate[t % 12] += m.eaten.sum((0, 1))
    return ate, h.n / 9


def one(job):
    body, mix, (floor, browse) = job
    d, n = diet(body, floor, browse, mix=mix)
    return job, d, n


if len(sys.argv) > 1 and __name__ == "__main__":  # one process: every body, mix and ground, shares by season and food
    ways = list(product(map(int, sys.argv[3].split(",")), map(float, sys.argv[2].split(",")), ((300, 50), (300, 200), (800, 50), (800, 200))))
    np.save(sys.argv[1], np.array([[b, m, *g, *d.ravel(), n] for (b, m, g), d, n in map(one, ways)]))
elif __name__ == "__main__":
    mixes, grounds = (0.25, 0.35, 0.5, 0.7, 1.0), ((300, 50), (300, 200), (800, 50), (800, 200), (800, 2), (800, 8))
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(one, product((3, 8, 21, 31) if os.environ.get("WINTER") else (3, 8, 22, 31), mixes, grounds)))
    for name, v in (("Poland", POLAND), ("Veluwe", VELUWE), ("Jutland", JUTLAND)):
        print(f"{name}: " + ", ".join(f"{k} {x:.2f}" for k, x in zip(SEASONS, v)))
    print("| mix | floor, browse kg/ha | " + " | ".join(SEASONS) + " | off Poland | off Veluwe |\n|" + "---|" * 8)
    for mix, g in product(mixes, grounds):
        d = np.nanmean([x for j, x, _ in got if j[1] == mix and j[2] == g], 0)[:, 3]
        print(f"| {mix} | {g[0]}, {g[1]} | " + " | ".join(f"{x:.2f}" for x in d) + f" | {np.abs(d - POLAND).mean():.2f} | {np.abs(d - VELUWE).mean():.2f} |")
