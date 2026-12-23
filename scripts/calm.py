"""Which pasture holds a herd that swings no more than Rum's (docs/predictions.md 39).
uv run python scripts/calm.py pick          the draws of the joint fit that keep to Rum's counts to 1985
uv run python scripts/calm.py CASE SEED...  CASE: base-5, base-10, base-14, patch-10, or draw number and side such as d7-10
uv run python scripts/calm.py tell"""

import sys
from pathlib import Path

import numpy as np
from joint import build, draws

from wights import RED_DEER, Herd
from wights.standin import Square, Supply
from wights.start import founders

YEARS, SETTLE = 100, 20


def pick():
    seen = np.loadtxt("data/rum_counts_building.csv", delimiter=",", skiprows=1)[:, 1]
    z = np.concatenate([np.load(f"out/rum_trips_{p}.npz")["out"] for p in range(4)])[:, 1, :, 0]  # draw, year from 1974, with trips
    told = z / z[:, :1] * seen[0]
    err = np.sqrt(np.mean(np.log(np.maximum(told, 1) / seen[: z.shape[1]]) ** 2, 1))
    return [(int(i), float(err[i])) for i in np.argsort(err)]


def live(case, seed):
    what, side = case.split("-")
    km = float(side)
    species, supply = (RED_DEER, Supply(patch=0.5 if what == "patch" else 0.0)) if what[0] != "d" else build(draws()[int(what[1:])])
    sq = Square(km * 1000, 100.0, seed, supply)
    h = Herd(sq.land, sq.standing(5), seed, 5, species)
    founders(h, int(8 * km**2), seed)
    n = []
    for _ in range(YEARS):
        n.append(int((h.years >= 1).sum()))
        for _ in range(12):
            if h.n:
                h.step(sq.food(h.month, h.standing))
    np.savez(f"out/calm/{case}_{seed}.npz", n=np.array(n), km2=km**2)


def swing(n):
    return [n[i : i + 12].max() / max(n[i : i + 12].min(), 1) for i in range(SETTLE, len(n) - 11)]


if __name__ == "__main__":
    Path("out/calm").mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "pick":
        print([(i, round(e, 2)) for i, e in pick()[:12]])
    elif sys.argv[1] == "tell":
        for case in sorted({p.stem.rsplit("_", 1)[0] for p in Path("out/calm").glob("*.npz")}):
            z = [np.load(p) for p in sorted(Path("out/calm").glob(f"{case}_*.npz"))]
            s = np.concatenate([swing(q["n"]) for q in z])
            late = np.concatenate([q["n"][SETTLE:] / q["km2"] for q in z])
            print(f"{case:9s} {len(z)} herds, died out {sum(q['n'][-1] == 0 for q in z)}; deer per km2, least, middle, most {late.min():.1f} {np.median(late):.1f} {late.max():.1f}; swing in 12 counts, middle {np.median(s):.1f}, at or under Rum's 1.7: {np.mean(s <= 1.7):.0%}")
    else:
        for seed in sys.argv[2:]:
            live(sys.argv[1], int(seed))
