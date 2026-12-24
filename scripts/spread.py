"""How fast deer fill open ground from one edge (docs/predictions.md 59).
scripts/spread.py NAME DRAW... [field=value ...] [side=12000] [years=60] [seed=0] [luck=0] [long=0]     out/spread/<NAME>_<draw>.npz: every November's deer: year, ident, dam, sex, days old, home x and y
long: m from west to east, if not a square. With far=1 to 3 (species.py) what counts as full is the ground's usual number.
scripts/spread.py tell NAME [side=12000]"""

import sys
from pathlib import Path

import numpy as np




def live(species, supply, seed, side, years, luck=0, long=0, room=None):
    from wights import Herd
    from wights.engine import built
    from wights.wealdplants import WealdPlants

    sq = WealdPlants((side, long) if long else side, 100.0, seed, supply)
    if species.far > 0:  # room counts all deer, far_full those of a year and over
        species = species._replace(far_full=0.8 * float((sq.cover.mean((0, 1)) * room).sum()))
    h = Herd(sq.land, sq.standing(5), seed, 5, species)
    sq.seed, h.seed = seed + luck, seed + luck  # the same ground and first deer, other weather and chances
    for _ in range(5):
        h.step(sq.food(h.month, h.standing))
    rng = np.random.default_rng([seed, 59])
    n = 40
    sex, age = (np.arange(n) % 4 == 3).astype(int), rng.integers(2, 9, n) + 0.4
    kg = np.where(sex == 1, np.interp(age, [2.4, 3.4, 5.4], [70, 95, 117]), np.interp(age, [2.4, 3.4, 5.4], [67, 72, 76]))
    h.add(sex, np.round(age * 365).astype(int), kg * [built(species, h.seed, h.next_id + i) for i in range(n)], 0.08, rng.uniform(0, 500, n), rng.uniform(0, side, n))
    h.a["conceived"][h.a["sex"] == 0] = 285
    rows = []
    for y in range(years + 1):
        if h.n == 0:
            break
        a = h.a
        rows.append(np.column_stack([np.full(h.n, y), a["ident"], a["dam"], a["sex"], np.round(h.years * 365), a["hx"], a["hy"]]))
        for _ in range(12 if y < years else 0):
            h.step(sq.food(h.month, h.standing))
    return np.concatenate(rows).astype(np.float32)


def front(r, side, sex, old, least):
    """By year, the furthest km from the edge that holds `least` deer per km2 with all km before it, 0 if none."""
    out = []
    for y in range(int(r[:, 0].max()) + 1):
        q = r[(r[:, 0] == y) & (r[:, 3] == sex) & (r[:, 4] >= old * 365)]
        d = np.bincount((q[:, 5] // 1000).astype(int), minlength=int(side // 1000)) / (side / 1000)
        out.append(int(np.argmin(np.append(d >= least, False))))
    return np.array(out)


def tell(name, side):
    speeds = []
    for f in sorted(Path("out/spread").glob(f"{name}_*.npz")):
        r = np.load(f)["rows"]
        far = lambda s, old: [q[:, 5].max() / 1000 if len(q := r[(r[:, 0] == y) & (r[:, 3] == s) & (r[:, 4] >= old * 365)]) else np.nan for y in (10, 30, 60)]  # noqa: E731, B023
        f1 = front(r, side, 0, 2, 1.0)
        f1 = np.maximum.accumulate(f1)
        a, b = min(2, f1.max()), min(int(side // 1000) - 3, f1.max())  # clear of both edges
        y0, y1 = np.argmax(f1 >= a), np.argmax(f1 >= b)
        v = (b - a) / (y1 - y0) if y1 > y0 else np.nan
        speeds.append(v)
        born = {int(i): (x, z) for i, x, z in r[(r[:, 0] >= 0) & (r[:, 3] == 0)][:, [1, 5, 6]]}
        first = {}
        for _, i, d, s, a, x, z in r[(r[:, 3] == 0) & (r[:, 4] >= 1095)]:
            first.setdefault(int(i), (int(d), x, z))
        off = [np.hypot(x - born[d][0], z - born[d][1]) for d, x, z in first.values() if d in born]
        n = [(r[:, 0] == y).sum() for y in (10, 30, 60)]
        print(f"{f.stem}: deer {n}; hinds at 1 per km2 to km {f1[::10]}, {v:.3f} km a year from km {a} to {b}; furthest hind {np.round(far(0, 2), 1)}, stag {np.round(far(1, 3), 1)}; daughters of three from the mother's last home, middle and nine in ten {np.round(np.percentile(off, [50, 90])) if off else None} m")
    print("km a year, low, middle, high:", np.round(np.nanpercentile(speeds, [10, 50, 90]), 3))


if __name__ == "__main__":
    change = {k: float(x) for k, x in (a.split("=") for a in sys.argv[2:] if "=" in a)}
    side, years = change.pop("side", 12000.0), int(change.pop("years", 60))
    luck, long = int(change.pop("luck", 0)), change.pop("long", 0.0)
    seed = int(change.pop("seed", 0))  # added to the draw's number
    if sys.argv[1] == "tell":
        tell(sys.argv[2], side)
    else:
        from joint import build, draws

        from wights.coarse import load

        Path("out/spread").mkdir(parents=True, exist_ok=True)
        for i in (int(a) for a in sys.argv[2:] if "=" not in a):
            s, p = build(draws()[i])
            np.savez_compressed(f"out/spread/{sys.argv[1]}_{i}.npz", rows=live(s._replace(**change), p, i + seed, side, years, luck, long, load(f"data/coarse/{i}.npz").room if change.get("far") else None))
