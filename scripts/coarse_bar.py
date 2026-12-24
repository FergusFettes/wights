"""The third test of the 1 km form: is it nearer to the fine runs than one fine run is to its twin (docs/predictions.md 60)? scripts/coarse_bar.py A,B SEED DRAW... [tries=10]
A and B: names of two fine runs on the same ground, of other luck."""

import sys

import numpy as np
from coarse_check import pace, reach, start, told
from coarse_rates import SIDE, ground
from spread import front

from wights.coarse import Coarse, load

NAMES = ("deer per km2", "swing", "share of hinds", "front, unbroken", "front, furthest")


def furthest(r):
    """By year, the furthest km with one hind of two or more per km2, whatever lies behind."""
    q = r[(r[:, 3] == 0) & (r[:, 4] >= 730)]
    n = np.zeros((int(r[:, 0].max()) + 1, SIDE))
    np.add.at(n, (q[:, 0].astype(int), np.clip(q[:, 5] // 1000, 0, SIDE - 1).astype(int)), 1 / SIDE)
    return np.array([np.flatnonzero(m >= 1).max(initial=-1) + 1 for m in n])


def far(c):
    _, sex, age, x, _ = c.deer
    return np.flatnonzero(np.bincount(x[(sex == 0) & (age >= 2)].astype(int), minlength=SIDE) / SIDE >= 1).max(initial=-1) + 1


if __name__ == "__main__":
    names, seed = sys.argv[1].split(","), int(sys.argv[2])
    tries = int(next((a.split("=")[1] for a in sys.argv if "tries=" in a), 10))
    fine, form = [], []
    for i in (int(a) for a in sys.argv[3:] if "=" not in a):
        both = []
        for name in names:
            r = np.load(f"out/spread/{name}_{i}.npz")["rows"]
            T = int(r[:, 0].max())
            at = [r[r[:, 0] == y] for y in range(T + 1)]
            both.append((*told(np.array([len(q) for q in at]), np.array([(q[:, 3] == 0).mean() for q in at]), pace(front(r, 1000 * SIDE, 0, 2, 1.0))), pace(furthest(r))))
        rates, out = load(f"data/coarse/{i}.npz"), []
        for t in range(tries):
            c, log = Coarse(*start(at[0]), ground(i, seed) @ rates.room, rates, seed=100 + t), []
            for _ in range(T + 1):
                log.append((c.n, (c.deer[1] == 0).mean() if c.n else np.nan, reach(c), far(c)))
                c.step()
            log = np.array(log)
            out.append((*told(log[:, 0], log[:, 1], pace(log[:, 2])), pace(log[:, 3])))
        fine.append(both)
        form.append(np.nanmedian(out, 0))
        print(f"draw {i:>2}: " + "; ".join(f"{n} {a:.2f} {b:.2f} | {c:.2f} ({lo:.2f} to {hi:.2f})" for n, a, b, c, lo, hi in zip(NAMES, *both, form[-1], np.nanmin(out, 0), np.nanmax(out, 0))))
    fine, form = np.log(np.array(fine)), np.log(np.array(form))[:, None]
    off, bar = np.sqrt(((form - fine) ** 2).mean((0, 1))), np.sqrt(((fine[:, 0] - fine[:, 1]) ** 2).mean(0))
    for n, a, b, m in zip(NAMES, off, bar, (form - fine).mean((0, 1))):
        print(f"{n:16s} 1 km form from a fine run {a:.3f}, one twin from the other {b:.3f}: {'within' if a <= b else 'OUTSIDE'}; on the whole {np.exp(m) - 1:+.0%}")
