"""All sourced numbers drawn together from their ranges (docs/evidence.md). part of 4, 50 draws each: out/joint<part>.npz
Each draw: 45 years on a 5 km square, then Rum's building years with Tiree's weather from Rum's 1974 density."""
import sys
import warnings
from dataclasses import replace

import numpy as np

from wights import RED_DEER, Herd
from wights.standin import AIR, Square, Supply
from wights.start import founders

warnings.simplefilter("ignore")
BODY = dict(me=(15, 16), keep_summer=(0.63, 0.80), keep_winter=(0.45, 0.57), thrift=(0.20, 0.45), full=(600, 1900), bite=(95, 125), vary=(0.04, 0.08), gut_x=(0.9, 1.1), gut_size=(-0.1, 0.15),
            young_gut=(1.0, 1.4), womb_gut=(0, 0.35), milk_gut=(0.4, 1.0), lean_eff=(0.12, 0.30), heat_x=(0, 1.3), frail=(0, 0.00159))  # fmt: skip
FOOD = dict(grassland=(1900, 5000), heath_x=(0.5, 1.5), wet_x=(1.0, 2.0), wood_x=(0.4, 1.9), grass_cover=(0.05, 0.25), pick=(-0.08, 0.04), dead=(-0.08, 0.11), heather=(-0.05, 0.01),
            life=(500, 1000), wind=(0, 8), vary_growth=(0.13, 0.30))  # fmt: skip
NAMES = [*BODY, *FOOD]
RANGE = np.array([*BODY.values(), *FOOD.values()], float)


def draws(n=200):
    rng = np.random.default_rng(2)
    u = (np.array([rng.permutation(n) for _ in NAMES]).T + rng.random((n, len(NAMES)))) / n
    return RANGE[:, 0] + u * (RANGE[:, 1] - RANGE[:, 0])


def build(d):
    d = dict(zip(NAMES, d))
    s = {k: d[k] for k in BODY if k not in ("gut_x", "heat_x")}
    s.update(gut=RED_DEER.gut * d["gut_x"], gut_swing=RED_DEER.gut_swing * d["gut_x"], heat=RED_DEER.heat * d["heat_x"])
    g = d["grass_cover"]
    rest = np.array([0.45, 0.30, 0.10]) * (1 - g) / 0.85
    p = Supply(grassland=d["grassland"], heath=(700 * d["heath_x"], 1300 * d["heath_x"]), wet=(1800 * d["wet_x"], 200 * d["wet_x"]), wood=(800 * d["wood_x"], 150 * d["wood_x"]),
               cover=(g, *rest), pick=d["pick"], dead=d["dead"], heather=d["heather"], life=d["life"], wind=d["wind"], vary_growth=d["vary_growth"])  # fmt: skip
    return RED_DEER._replace(**s), p


def measured(p):
    """The draw's supply with grass at its measured worth: its own offsets on live and dead, drawn round the old table, laid within what was measured instead, 0.025 either way (docs/predictions.md 95)."""
    lay = lambda v, name: 0.05 * (v - dict(zip(NAMES, RANGE))[name][0]) / np.ptp(dict(zip(NAMES, RANGE))[name]) - 0.025  # noqa: E731
    return replace(p, worth=1.0, pick=lay(p.pick, "pick"), dead=lay(p.dead, "dead"))


def winter(s, p):
    """A draw's deer and supply with the winter of docs/predictions.md 97."""
    return s._replace(one_day=1, sward=3.0, sward_june=8.0, heath_days=1.0, keep_least=0.30, keep_winter=0.9 * s.keep_winter, frail_at=7.1), measured(p)


def tiree():
    t = np.loadtxt("data/tiree_monthly_1960_1985.csv", delimiter=",", skiprows=1)
    return {(int(r[0]), int(r[1]) - 1): (r[2] + r[3]) / 2 for r in t}


def run(species, supply, years, start, first=5, seed=0, weather=None, side=5000.0, ground=Square, females=0.55):
    sq = ground(side, 100.0, seed, supply, weather)
    h = Herd(sq.land, sq.standing(5), seed, first, species)
    founders(h, start, seed, females)
    out = np.full((years, 9), np.nan)  # n, hinds, winter calves, prime hinds, heather in winter, calving over 3, calving at 3, hind kg in October, winter prime stags
    for y in range(years):
        a = h.a
        if h.n == 0:
            out[y:, 0] = 0
            break
        age = np.round((h.month // 12 * 365 + 151 - a["born"]) / 365)
        who, sex, dam = a["ident"].copy(), a["sex"].copy(), a["dam"].copy()
        f = sex == 0
        out[y, 0], out[y, 1] = (age >= 1).sum(), (f & (age >= 1)).sum()
        ate = np.zeros(4)
        dead, first_id, oct_ids = [], h.next_id, None
        for m in range(12):
            o = h.step(sq.food(h.month, h.standing))
            dead.append(o.deaths)
            if m == 0:
                pass
            if m == 3:
                oct_ids = h.a["ident"][h.years < 1]
            if m == 4:
                q = (h.a["sex"] == 0) & (h.years > 4)
                out[y, 7] = h.kg[q].mean() if q.any() else np.nan
            if m in (6, 7, 8):
                ate += o.eaten.sum((0, 1))
        d = np.concatenate(dead)
        gone = set(d[:, 1])
        live = np.array([i not in gone for i in who])
        if len(oct_ids):
            out[y, 2] = np.mean([i not in gone for i in oct_ids])
        prime = (age >= 2) & (age < 9)
        out[y, 3] = live[f & prime].mean() if (f & prime).any() else np.nan
        out[y, 8] = live[~f & prime].mean() if (~f & prime).any() else np.nan
        out[y, 4] = ate[2] / max(ate.sum(), 1e-9)
        dams = np.concatenate([h.a["dam"][h.a["ident"] >= first_id], d[d[:, 1] >= first_id, 7]])
        out[y, 5] = np.isin(who[f & (age > 3)], dams).mean() if (f & (age > 3)).any() else np.nan
        out[y, 6] = np.isin(who[f & (age == 3)], dams).mean() if (f & (age == 3)).any() else np.nan
    return out


if __name__ == "__main__":
    part = int(sys.argv[1])
    D, w = draws(), tiree()
    long, rum = [], []
    for i in range(part * 50, (part + 1) * 50):
        s, p = build(D[i])
        long.append(run(s, p, 45, 600, seed=i % 5))
        rum.append(run(s, p, 11, 430, first=12 * 1974 + 5, seed=i % 5, weather=w))
    np.savez_compressed(f"out/joint{part}.npz", draws=D[part * 50 : (part + 1) * 50], names=NAMES, long=long, rum=rum)
