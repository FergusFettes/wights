"""One crash month by month, and herds given one bad year or two good ones (docs/predictions.md 71).
scripts/crash_trace.py trace SEED | set [old] [field=value] | winters [old] [mosaic] [vary=0.08] [patch=0.21] [diet=1]     old: the default body, else the working one. mosaic: each cell one kind of ground"""

import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import product

import numpy as np
from crash_rate import KM2, WORK, N

from wights import RED_DEER, Herd
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import Supply, smooth
from wights.start import founders

SETS = {"even": {}, "one at 0.8": {40: 0.8}, "one at 0.7": {40: 0.7}, "one at 0.6": {40: 0.6}, "two at 1.3": {40: 1.3, 41: 1.3}, "two at 1.3, one at 0.7": {40: 1.3, 41: 1.3, 42: 0.7}}

SEEDS = (1, 2, 3, 4, 5)


def start(seed, supply, body=WORK, years=None, mosaic=False):
    share = (0.34, 0.33, 0.33)
    if mosaic:
        z = smooth(np.random.default_rng([seed, 10]), (N, N), 2)
        kind = np.digitize(z, np.quantile(z, (0.34, 0.67)))
        share = [(kind == k).astype(float) for k in range(3)]
    p = Pasture(Land(250.0, np.zeros((N, N)), np.ones((N, N), bool)), *share, seed=seed, supply=supply)
    if years is not None:
        p.year = lambda y, spread=None: years.get(y, 1.0)
    p.lay(np.random.default_rng([seed, 8]).uniform(0.2, 0.8, (N, N)))
    h = Herd(p.land, p.standing(0), seed, species=RED_DEER._replace(**body))
    founders(h, 100, seed=seed)
    return p, h


def given(job, months=12 * 45, patch=0.0, diet=0.0, mosaic=False, **more):
    """Deer per km2 on 1 December and the share of them dead by the end of April, winters from the 39th on."""
    name, seed, old = job
    p, h = start(seed, Supply(chill=0.0, patch=patch, diet=diet), ({} if old else WORK) | more, SETS.get(name), mosaic)
    out = []
    for t in range(months):
        if h.n == 0:
            break
        if t % 12 == 11:
            who, dead = h.n, 0
        m = h.step(p.food(h.month, h.standing))
        if t > 11 and t % 12 in (11, 0, 1, 2, 3):
            dead += len(m.deaths)
        if t > 11 and t % 12 == 3:
            out.append((t // 12, who / KM2, dead / who))
    return job, np.array(out)


def trace(body=WORK, seed=1):
    p, h = start(seed, Supply(chill=0.0), body)
    year, keep = [], []
    for t in range(12 * 70):
        if h.n == 0:
            break
        s, c = h.standing, p.cover
        kg = [(s[..., k] * c[..., g]).sum() / c[..., g].sum() for k, g in ((0, 0), (0, 1), (0, 2), (0, 3), (1, 0), (2, 1))]
        low = (s[..., 0] < 60).mean()
        old, sex, fat = h.years, h.a["sex"], h.fat_share
        cls = [(sex == 0) & (old >= 3) & (old < 9), (sex == 0) & (old >= 9), (sex == 1) & (old >= 3), (old >= 1) & (old < 3), old < 1]
        n = h.n
        m = h.step(p.food(h.month, h.standing))
        d = m.deaths
        a, x = d[:, 4] / 365, d[:, 5]
        die = [((x == 0) & (a >= 3) & (a < 9)).sum(), ((x == 0) & (a >= 9)).sum(), ((x == 1) & (a >= 3)).sum(), ((a >= 1) & (a < 3)).sum(), (a < 1).sum()]
        keep.append((t, n, p.much(t // 12), kg, low, [fat[c].mean() if c.any() else np.nan for c in cls], fat[cls[0]].std() if cls[0].any() else np.nan, [c.sum() for c in cls], die, d[:, 0], m.eaten.sum((0, 1))))
        year.append(len(d))
    lost = [sum(year[t : t + 6]) / keep[t][1] if keep[t][1] >= 100 else 0 for t in range(10, len(year) - 6, 12)]
    w = int(np.argmax(lost))
    first = 10 + 12 * w
    print(f"seed {seed}: worst winter, year {w}, took {lost[w]:.2f}; growth of the three years to it", [round(float(p.much(y)), 2) for y in range(w - 2, w + 1)], "deer per km2 each November before", [round(keep[10 + 12 * k][1] / KM2) for k in range(w - 6, w + 1)])
    days = np.sort(np.concatenate([keep[t][9] for t in range(first, first + 7)]))
    print(f"middle eight tenths of its deaths within {(days[int(0.9 * len(days))] - days[int(0.1 * len(days))]) / 7:.0f} weeks")
    print("| month | deer | green kg/ha: grassland, heath, wet, wood | dead grass | heather | cells under 60 kg green | fat %: prime hinds (sd), old, stags, young, calves | dead of each | ate kg a head a day |\n|" + "---|" * 9)
    for t, n, _, kg, low, fat, sd, num, die, _, ate in keep[first - 7 : first + 8]:
        f = [f"{100 * v:.0f}" for v in fat]
        f[0] += f" ({100 * sd:.1f})"
        print(f"| {t % 12 + 1} | {n} | {', '.join(f'{v:.0f}' for v in kg[:4])} | {kg[4]:.0f} | {kg[5]:.0f} | {low:.2f} | {', '.join(f)} | {', '.join(f'{a} of {b}' for a, b in zip(die, num, strict=True))} | {ate.sum() / n / 30.4:.1f} |")


if __name__ == "__main__":
    if sys.argv[1] == "trace":
        trace(seed=int(sys.argv[2]))
    elif sys.argv[1] == "winters":  # growth as dealt, against Oostvaardersplassen
        with ProcessPoolExecutor(4) as pool:
            got = np.concatenate([r[(r[:, 0] >= 10) & (r[:, 1] * KM2 >= 100)] for _, r in pool.map(partial(given, months=12 * 70, mosaic="mosaic" in sys.argv, **{k: float(v) for k, v in (a.split("=") for a in sys.argv if "=" in a)}), product(["dealt"], range(1, 9), ["old" in sys.argv]))])
        d = got[:, 2]
        print(f"{len(d)} winters: middle {np.median(d):.2f}, mean {d.mean():.2f}, worst {d.max():.2f}, half or more {(d >= 0.5).mean():.3f}, over 0.6 {(d > 0.6).mean():.3f}; eight tenths of them {np.quantile(d, 0.1):.2f} to {np.quantile(d, 0.9):.2f}")
    else:
        old = "old" in sys.argv
        more = {k: float(v) for k, v in (a.split("=") for a in sys.argv if "=" in a)}
        with ProcessPoolExecutor(4) as pool:
            got = dict(pool.map(partial(given, **more), product(SETS, SEEDS, [old])))
        print("| growth set by hand | deer per km2, 1 December, years 39 to 44 | share dead that winter |\n|---|---|---|")
        for name in SETS:
            for s in SEEDS:
                r = got[name, s, old][-6:]
                print(f"| {name}, seed {s} | {', '.join(f'{v:.0f}' for v in r[:, 1])} | {', '.join(f'{v:.2f}' for v in r[:, 2])} |")
