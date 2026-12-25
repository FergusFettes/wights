"""Weight, fat, calving and deaths of hinds by the number of deer about them, herds left alone on the ground of scripts/limit.py (docs/predictions.md 96).
uv run python scripts/crowded.py PROCESSES YEARS DRAW,DRAW... [today=1] [patches=1 | rum=1] [seeds=1,2] [field=value ...]; today=1 is the deer as they are; told=1 changes nothing but the name of the file, whose rows, made since 25 December 2026, end in follow()'s last seven; patches=1 the stand-in's food in patches of 100 m, snow=cm, with rum=1, lies on every day of every January and February; rum=1 puts them on the ground made for Rum, weald's plants, greens, heath and wet ground apart, and needs weald as checks/rum.py does; seeds of 100 and over there give every body a ground and weather of its own that no herd was tuned under"""

import sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np
from crash_rate import KM2, WORK, N
from joint import build, draws, measured

from wights import Herd
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import Square
from wights.start import founders

BANDS = (0, 10, 20, 30, 45, 60, 200)


def one(job):
    """A row a year from October: deer over a year per km2; kg and fat of hinds over three with a calf and without; how many of each and how many calved by July; share of calves, of prime hinds and of all dead by May; share of those over a year dead by next October; for hinds of 5 to 10 in November, without a calf and with, sd over mean of kg and of kg of fat, and how many."""
    d, seed, years, more = job
    s, supply = build(draws()[d])
    today, ground = dict(more).get("today"), [k for k in ("rum", "patches") if dict(more).get(k)]
    snow = dict(more).get("snow", 0.0)
    more = [(k, v) for k, v in more if k not in ("rum", "patches", "today", "told", "snow")]
    kinds = ({} if today else dict(one_day=1, sward=3.0, sward_june=8.0, heath_days=1.0, keep_least=0.30, keep_winter=0.9 * s.keep_winter)) | {k: v for k, v in more if k in s._fields}
    kinds |= {k[:-2]: getattr(s, k[:-2]) * v for k, v in more if k.endswith("_x")}  # frail_x: the draw's own, times that
    supply = replace(supply if today else measured(supply), chill=0.0, **{k: v for k, v in more if k not in s._fields and not k.endswith("_x")})
    if ground == ["patches"]:
        p = Square(5000.0, 100.0, seed, supply)
        h = Herd(p.land, p.standing(0), seed, species=s._replace(**WORK, **kinds))
        return follow(h, p, years, 0, seed)
    if ground:
        from wights.wealdplants import WealdPlants

        p = WealdPlants(5000.0, 100.0, d % 5 if seed < 100 else 100 * seed + d, replace(supply, chill=1.0))
        h = Herd(p.land, p.standing(5), seed, 5, s._replace(**WORK, **kinds))
        return follow(h, p, years, 5, snow=snow)
    p = Pasture(Land(250.0, np.zeros((N, N)), np.ones((N, N), bool)), 0.34, 0.33, 0.33, seed=seed, supply=supply)
    p.lay(np.random.default_rng([seed, 8]).uniform(0.2, 0.8, (N, N)))
    h = Herd(p.land, p.standing(0), seed, species=s._replace(**WORK, **kinds))
    return follow(h, p, years, 0, seed)


def kept(job):
    """one(), once: its rows are kept in out/crowded."""
    d, seed, years, more = job
    to = Path("out/crowded") / ("_".join([str(d), str(seed), str(years), *(f"{k}={v:g}" for k, v in more)]) + ".npy")
    if not to.exists():
        to.parent.mkdir(parents=True, exist_ok=True)
        np.save(to, one(job))
    return np.load(to)


def follow(h, p, years, start, seed=1, snow=0.0):
    founders(h, 100, seed=seed)
    rows, row, first, who, young, spread = [], None, 0, None, None, []
    for t in range(start, start + 12 * years):
        m, a = t % 12, h.a
        if m == 9 and rows:
            rows[-1] += [1 - np.isin(who[~young], a["ident"]).mean(), *spread]
        if m == 9:
            f, y = a["sex"] == 0, h.years
            sort = [f & (y > 3) & (a["calf"] >= 0), f & (y > 3) & (a["calf"] < 0)]
            ids = [a["ident"][c].copy() for c in sort]
            row = [(y >= 1).sum() / KM2] + [x[c].mean() if c.any() else np.nan for x in (h.kg, h.fat_share) for c in sort] + [c.sum() for c in sort]
            who, young, prime = a["ident"].copy(), y < 1, f & (y > 2) & (y < 9)
            first = h.next_id
        if m == 10 and row:
            f = (a["sex"] == 0) & (h.years >= 5) & (h.years < 11)
            sort = [f & (a["calf"] < 0), f & (a["calf"] >= 0)]
            spread = [x[c].std(ddof=1) / x[c].mean() if c.sum() > 4 else np.nan for x in (h.kg, h.kg * h.fat_share) for c in sort] + [c.sum() for c in sort]
        if m == 4 and row:
            left = np.isin(who, a["ident"])
            row += [1 - left[c].mean() if c.any() else np.nan for c in (young, prime, left | True)]
            alive = [w[np.isin(w, a["ident"])] for w in ids]
        if m == 7 and row:
            dams = a["dam"][a["ident"] >= first]
            rows.append(row + [np.isin(w, dams).sum() for w in alive] + [len(w) for w in alive])
        h.step(replace(p.food(h.month, h.standing), snow=np.full(28, snow) if m < 2 else ()))
    return np.array([r + [np.nan] * (21 - len(r)) for r in rows], float)


if __name__ == "__main__":
    procs, years = int(sys.argv[1]), int(sys.argv[2])
    more = tuple((k, float(v)) for k, v in (a.split("=") for a in sys.argv[4:] if not a.startswith("seeds=")))
    seeds = next(([int(x) for x in a[6:].split(",")] for a in sys.argv[4:] if a.startswith("seeds=")), [1] if dict(more).get("rum") else [1, 2])
    with ProcessPoolExecutor(procs) as pool:
        got = list(pool.map(kept, [(int(d), seed, years, more) for d in sys.argv[3].split(",") for seed in seeds]))
    r = np.concatenate([g[3:] for g in got if len(g) > 3])
    r = r[r[:, 0] * KM2 >= 25]
    print("| deer over a year per km2 | winters | kg with a calf, without | fat % | calve, with a calf at foot, without | calves dead by May | prime hinds | all |\n" + "|---" * 8 + "|")
    for lo, hi in zip(BANDS, BANDS[1:]):
        v = r[(r[:, 0] >= lo) & (r[:, 0] < hi)]
        if len(v):
            w = np.nanmean(v, 0)
            b = v[:, 10:14].sum(0)
            print(f"| {lo} to {hi} | {len(v)} | {w[1]:.0f}, {w[2]:.0f} | {100 * w[3]:.1f}, {100 * w[4]:.1f} | {b[0] / max(b[2], 1):.2f}, {b[1] / max(b[3], 1):.2f} | {w[7]:.2f} | {w[8]:.2f} | {w[9]:.2f} |")
    bad = [int((g[3:, 9] >= 0.5)[g[3:, 0] * KM2 >= 25].sum()) for g in got if len(g) > 3]
    ends = [g[-1, 0] for g in got if len(g)]
    print(f"herds {len(got)}, end over 2 deer per km2 {sum(e > 2 for e in ends)}; half or more dead in {100 * np.mean(r[:, 9] >= 0.5):.1f} winters of 100, in {sum(b > 0 for b in bad)} herds; middle {np.median(r[:, 0]):.0f} deer per km2")
