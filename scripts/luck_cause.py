"""What weather of the fine model makes a year good or bad for its deer: the years' luck as fitted (coarse_fit.py) set against the monthly air and yearly growth those same runs drew. scripts/luck_cause.py DRAW..."""

import sys

import numpy as np

from wights.coarse import load
from wights.standin import AIR_SD

RUNS = ((0, 60), (1000, 100), (2000, 100))  # seed and years of each run the rates were fitted on
NAMES = ("Nov-Jan", "Feb-Apr", "May-Jul", "Aug-Oct", "growth that year", "growth before")


def worth(t):
    """Each year's luck as one number: along the direction in which the classes mostly suffer together, up is good."""
    c = t - t.mean(0)
    v = np.linalg.svd(c, full_matrices=False)[2][0]
    return c @ (v * np.sign(v.sum()))


if __name__ == "__main__":
    for i in map(int, sys.argv[1:]):
        x = []
        for seed, years in RUNS:
            s = i + seed
            air = lambda m: AIR_SD[m % 12] * np.random.default_rng([s, 3, m]).standard_normal()  # noqa: E731, B023
            grow = lambda y: np.random.default_rng([s, 2, y]).standard_normal()  # noqa: E731, B023
            for y in range(10, years):
                a = np.array([air(10 + 12 * y + m) for m in range(12)]).reshape(4, 3).mean(1)
                x.append([*a, grow(y + 1), grow(y)])
        t = load(f"data/coarse/{i}.npz").years
        x, z = np.array(x), worth(t)
        if len(x) != len(z):
            raise ValueError(f"draw {i}: {len(z)} years fitted, {len(x)} run")
        x, z = (x - x.mean(0)) / x.std(0), (z - z.mean()) / z.std()
        b = np.linalg.lstsq(x, z, rcond=None)[0]
        print(f"draw {i}: explains {1 - ((z - x @ b) ** 2).mean():.2f}; sd of luck for one sd of " + ", ".join(f"{n} {v:+.2f}" for n, v in zip(NAMES, b)))
