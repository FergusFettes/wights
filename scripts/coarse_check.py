"""The 1 km form beside the fine model on the same ground and start (docs/predictions.md 60). scripts/coarse_check.py NAME DRAW... [seed=0] [drift=1] [tries=10]"""

import sys

import numpy as np
from coarse_rates import SIDE, ground
from spread import front

from wights.coarse import Coarse, load


def start(q):
    """Sex, age, home of one November's deer."""
    return q[:, 3], q[:, 4] // 365, *np.clip(q[:, 5:7].T / 1000, 0, SIDE - 1e-6)


def pace(f):
    f = np.maximum.accumulate(f)
    b = min(9, f.max())
    y = np.argmax(f >= b) - np.argmax(f >= 2)
    return (b - 2) / y if b > 2 and y > 0 else np.nan


def reach(c):
    """Furthest km with a hind of two or more per km2 and all before it."""
    _, sex, age, x, _ = c.deer
    return int(np.argmin(np.append(np.bincount(x[(sex == 0) & (age >= 2)].astype(int), minlength=SIDE) / SIDE >= 1.0, False)))


def told(total, fem, pc):
    late = total[len(total) // 2 :]
    return late.mean() / SIDE**2, np.diff(np.log(np.maximum(late, 1))).std(), fem[len(fem) // 2 :].mean(), pc


if __name__ == "__main__":
    o = {k: float(v) for k, v in (a.split("=") for a in sys.argv[2:] if "=" in a)}
    print("deer per km2, yearly change (sd of log), share of hinds, front km a year: fine | 1 km form, middle and range")
    for i in (a for a in sys.argv[2:] if "=" not in a):
        r = np.load(f"out/spread/{sys.argv[1]}_{i}.npz")["rows"]
        T = int(r[:, 0].max())
        at = [r[r[:, 0] == y] for y in range(T + 1)]
        fine = told(np.array([len(q) for q in at]), np.array([(q[:, 3] == 0).mean() for q in at]), pace(front(r, 1000 * SIDE, 0, 2, 1.0)))
        rates = load(f"data/coarse/{i}.npz")
        room = ground(int(i), int(o.get("seed", 0))) @ rates.room
        out = []
        for t in range(int(o.get("tries", 10))):
            c = Coarse(*start(at[0]), room, rates, seed=100 + t, drift=o.get("drift", 1.0))
            log = []
            for _ in range(T + 1):
                log.append((c.n, (c.deer[1] == 0).mean() if c.n else np.nan, reach(c)))
                c.step()
            log = np.array(log)
            out.append(told(log[:, 0], log[:, 1], pace(log[:, 2])))
        out = np.array(out)
        print(f"draw {i:>2}: " + "; ".join(f"{a:.2f} | {np.nanmedian(b):.2f} ({np.nanmin(b):.2f} to {np.nanmax(b):.2f})" for a, b in zip(fine, out.T)))
