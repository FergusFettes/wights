"""Settled herds nobody shoots, and the twig they take per km2, on 5 km squares of wood and hill by how readily they take live grass in winter and twig (docs/predictions.md 120).
uv run python scripts/settled_twig.py OUT BODY SEED W MIX  |  uv run python scripts/settled_twig.py tell OUT"""

import sys
from pathlib import Path

import numpy as np

sys.path[:0] = ["scripts", "checks"]
YEARS, READ = 45, 20


def run(out, body, seed, w, mix):
    """Rows by year: deer over the year, kg eaten of live, dead, heather, twig, dead deer, and those over a year old in October, all per km2; twig offered per km2."""
    from dataclasses import replace

    from browse_square import KM, N, woods
    from joint import build, draws, winter
    from rum import BODY

    from wights import Herd
    from wights.herd import Land
    from wights.pasture import Pasture
    from wights.standin import smooth
    from wights.start import founders

    crowns, on = woods(seed)
    wet = smooth(np.random.default_rng([seed, 86]), N, 5)
    low, mid = np.quantile(wet, [0.3, 0.6])
    s, supply = winter(*build(draws()[body]))
    s = s._replace(**BODY["working"])._replace(sward=w, twig_mix=mix, grow=0.75 * s.grow, grow_m=0.52, frail=0.47 * s.frail, frail_at=7.1)
    land = Land(100.0, np.zeros((N, N)), np.ones((N, N), bool))
    p = Pasture(land, wet < low, wet >= mid, (wet >= low) & (wet < mid), seed=seed, supply=replace(supply, stand=1.0, thick=1.0))
    p.lay(crowns, on.sum(-1))
    h = Herd(land, p.standing(0), seed, species=s)
    founders(h, 10 * KM * KM, seed=seed)
    rows = np.zeros((YEARS, 7))
    for t in range(12 * YEARS):
        if h.month % 12 == 9:
            rows[t // 12, 6] = (h.years >= 1).sum() / KM**2
        o = h.step(p.food(h.month, h.standing))
        rows[t // 12, :6] += np.r_[h.n / 12, o.eaten.reshape(-1, 4).sum(0), (o.deaths[:, 4] > 365).sum()] / KM**2
    Path(out).mkdir(parents=True, exist_ok=True)
    np.savez(Path(out) / f"{body}_{seed}_{w:g}_{mix:g}.npz", rows=rows, offer=on.sum(-1).mean() * 100)


def tell(out):
    Z = {tuple(map(float, p.stem.split("_"))): np.load(p) for p in Path(out).glob("*.npz")}
    R = {k: z["rows"][-READ:].mean(0) for k, z in Z.items()}
    arms = sorted({k[2:] for k in R})
    who = sorted({k[:2] for k in R})
    seeds = sorted({s for _, s in who})
    print("| w | twig weight | deer per km2 | twig kg a deer | twig t per km2 a year | share of the twig offered |\n" + "|---" * 6 + "|")
    for a in arms:
        by = []
        for s in seeds:
            v = np.array([R[(b, q, *a)] for b, q in who if q == s and (b, q, *a) in R])
            off = np.array([Z[(b, q, *a)]["offer"] for b, q in who if q == s and (b, q, *a) in R])
            by.append([np.median(v[:, 0]), np.median(v[:, 4] / np.maximum(v[:, 0], 0.01)), np.median(v[:, 4]) / 1000, np.median(v[:, 4] / off)])
        by = np.array(by)
        print(f"| {a[0]:g} | {a[1]:g} | " + " | ".join(", ".join(f"{x:.{n}f}" for x in by[:, k]) for k, n in enumerate((0, 0, 1, 2))) + " |")
    first = np.median([z["rows"][-READ:-READ // 2, 0].mean() / max(z["rows"][-READ // 2 :, 0].mean(), 0.01) for z in Z.values()])
    print(f"deer, first ten years read over last ten: {first:.2f}; {len(R)} runs")
    for x, y, name in (((3.0, lo), (10.0, hi), f"w 3, twig {lo} to w 10, twig {hi}") for lo, hi in ((arms[0][1], arms[-1][1]), (arms[-1][1], arms[0][1]), (arms[0][1],) * 2, (arms[-1][1],) * 2)):
        r = [R[(*k, *y)][4] / max(R[(*k, *x)][4], 1.0) for k in who if (*k, *x) in R and (*k, *y) in R]
        print(f"{name}: twig per km2 x{np.median(r):.2f} ({np.min(r):.2f} to {np.max(r):.2f})")


if __name__ == "__main__":
    if sys.argv[1] == "tell":
        tell(sys.argv[2])
    else:
        run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]))
