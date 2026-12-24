"""Deer passed to the 1 km form and back, beside the same herd left alone (docs/predictions.md 60, mark 4).
scripts/passing.py bodies DRAW... [seed=3000]     out/pass/bodies_<draw>.npy, what new bodies are drawn from
scripts/passing.py pairs DRAW [first=0] [tries=1]     out/pass/pairs_<draw>_<first>.npz: by try, size, left alone or passed: deer, hinds and mean kg by November
scripts/passing.py tell"""

import copy
import sys
from pathlib import Path

import numpy as np

SIZES, YEARS, SIDE = (5, 20, 200), 20, 5
OUT = Path("out/pass")


def begin(i, seed, side, party=None):
    """A herd on fresh ground in November, its plants, and room and past deer of its ground by km2."""
    from joint import build, draws

    from wights import Herd
    from wights.coarse import load
    from wights.engine import built
    from wights.wealdplants import WealdPlants

    species, supply = build(draws()[i])
    sq = WealdPlants(1000.0 * side, 100.0, seed, supply)
    h = Herd(sq.land, sq.standing(5), seed, 5, species)
    for _ in range(5):
        h.step(sq.food(h.month, h.standing))
    rng = np.random.default_rng([seed, 60])
    sex, age = np.array([0, 0, 1, 1]), rng.integers(3, 8, 4) + 0.4
    if party:
        sex, age = (np.arange(party) % 4 == 3).astype(int), rng.integers(2, 9, party) + 0.4
    kg = np.where(sex == 1, np.interp(age, [2.4, 3.4, 5.4], [70, 95, 117]), np.interp(age, [2.4, 3.4, 5.4], [67, 72, 76]))
    h.add(sex, np.round(age * 365).astype(int), kg * [built(species, seed, w) for w in range(len(sex))], 0.08, *(rng.uniform(0.4, 0.6, (2, len(sex))) * 1000 * side))
    h.a["conceived"][h.a["sex"] == 0] = 285
    room = sq.cover.reshape(side, 10, side, 10, -1).mean((1, 3)) @ load(f"data/coarse/{i}.npz").room
    return h, sq, room, np.zeros((side, side))


def remember(past, h):
    from wights.coarse import SLOW

    heads = np.histogram2d(h.a["hy"], h.a["hx"], bins=past.shape, range=[[0, 1000 * past.shape[0]], [0, 1000 * past.shape[1]]])[0]
    return past + (heads - past) / SLOW


def year(h, sq):
    for _ in range(12):
        h.step(sq.food(h.month, h.standing))


def look(h):
    return h.n, (h.a["sex"] == 0).sum(), h.kg.sum(), h.a["fat"].sum() / 1e9


def bodies(i, seed):
    from wights.passing import bodies as rows

    h, sq, room, past = begin(i, seed + i, 6, 24)
    out = []
    for _ in range(60):
        year(h, sq)
        past = remember(past, h)
        out.append(rows(h, past, room))
    np.save(OUT / f"bodies_{i}.npy", np.concatenate(out))


def through(h, past, room, table):
    """The same herd, down and up again on the same ground."""
    from wights import Herd
    from wights.passing import down, up

    new = Herd(h.land, h.standing, h.seed, h.month, h.s)
    up(new, down(h), table, past, room)
    a, b = np.argsort(h.a["ident"]), np.argsort(new.a["ident"])
    if h.n != new.n or any((h.a[k][a] != new.a[k][b]).any() for k in ("ident", "sex", "dam")) or np.abs(h.a["hx"][a] - new.a["hx"][b]).max() > 1e-6:
        raise ArithmeticError("the passing lost or changed a deer")
    return new


def pairs(i, first, tries):
    table = np.load(OUT / f"bodies_{i}.npy")
    out = np.full((tries, len(SIZES), 2, YEARS + 1, 4), np.nan)
    for t in range(tries):
        h, sq, room, past = begin(i, 5000 + 100 * i + first + t, SIDE)
        met = {}
        for y in range(90):
            year(h, sq)
            past = remember(past, h)
            if h.n == 0:
                break
            for k, size in enumerate(SIZES):
                if k not in met and h.n >= size:
                    met[k] = y
                    g, own = through(h, past, room, table), copy.copy(sq)
                    out[t, k, 1] = 0
                    out[t, k, 1, 0] = look(g)
                    for z in range(1, YEARS + 1):
                        if g.n:
                            year(g, own)
                            out[t, k, 1, z] = look(g)
            for k, y0 in met.items():
                if y - y0 <= YEARS:
                    out[t, k, 0, y - y0] = look(h)
            if len(met) == len(SIZES) and y - met[len(SIZES) - 1] >= YEARS:
                break
        for k, y0 in met.items():
            out[t, k, 0] = np.where(np.isnan(out[t, k, 0]), 0, out[t, k, 0])
    np.savez_compressed(OUT / f"pairs_{i}_{first}.npz", out=out)


def tell():
    v = np.concatenate([np.load(f)["out"] for f in sorted(OUT.glob("pairs_*.npz"))])
    for k, size in enumerate(SIZES):
        q = v[~np.isnan(v[:, k, 0, 0, 0]), k]
        print(f"herds first met at {size} or more: {len(q)}; weight at passing {np.median(q[:, 1, 0, 2] / q[:, 0, 0, 2]):.3f} of the same herd's, fat {np.median(q[:, 1, 0, 3] / q[:, 0, 0, 3]):.3f}")
        for y in (1, 5, 20):
            a, b = q[:, 0, y, 0], q[:, 1, y, 0]
            d = b.mean() / a.mean()
            boot = [b[j].mean() / a[j].mean() for j in np.random.default_rng(0).integers(len(q), size=(4000, len(q)))]
            print(f"  after {y:2d} years: deer left alone {a.mean():6.1f}, passed {b.mean():6.1f}, ratio {d:.3f} (95 % {np.percentile(boot, 2.5):.3f} to {np.percentile(boot, 97.5):.3f}); died out {(a == 0).sum()} and {(b == 0).sum()}, only one of the two {((a == 0) & (b > 0)).sum()} and {((b == 0) & (a > 0)).sum()}; hinds {np.nansum(q[:, 0, y, 1]) / a.sum():.3f} and {np.nansum(q[:, 1, y, 1]) / b.sum():.3f}")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    o = {k: int(x) for k, x in (a.split("=") for a in sys.argv[2:] if "=" in a)}
    which = [int(a) for a in sys.argv[2:] if "=" not in a]
    if sys.argv[1] == "tell":
        tell()
    for i in which:
        if sys.argv[1] == "bodies":
            bodies(i, o.get("seed", 3000))
        else:
            pairs(i, o.get("first", 0), o.get("tries", 1))
