"""Calves dead by a year old in herds held at 5, 10 and 15 deer per km2, by sex, summer and winter (docs/predictions.md 77). uv run python scripts/first_year.py [field=value ...]"""

import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np
from crash_rate import WORK, N

from wights import RED_DEER, Herd, hold
from wights.herd import Land
from wights.pasture import Pasture
from wights.start import founders

SEEDS = range(5)


def one(job):
    """By sex: born, alive at the end of October, left after the taking, alive in June. All born from the 20th year to the 39th."""
    at, seed, more = job
    p = Pasture(Land(250.0, np.zeros((N, N)), np.ones((N, N), bool)), 0.34, 0.33, 0.33, seed=seed)
    p.lay(np.random.default_rng([seed, 8]).uniform(0.2, 0.8, (N, N)))
    h = Herd(p.land, p.standing(0), seed, species=RED_DEER._replace(**(WORK | more)))
    founders(h, 100, seed=seed)
    out, first, left = np.zeros((2, 4)), 0, np.empty(0)
    for t in range(12 * 40):
        m = t % 12
        young = h.years < 1
        sexes = lambda q: np.bincount(h.a["sex"][q], minlength=2)  # noqa: E731, B023
        if m == 5 and t > 12 * 20:
            out[:, 3] += sexes(np.isin(h.a["ident"], left))
        if m == 4:
            first = h.next_id
        if m == 10:
            born = h.next_id - first
            alive = sexes(young)
            if t > 12 * 20 - 12 and t < 12 * 39:
                out[:, 0] += born / 2  # the engine gives each sex one chance in two
                out[:, 1] += alive
            hold(h, at)
            left = h.a["ident"][h.years < 1]
            if t > 12 * 20 - 12 and t < 12 * 39:
                out[:, 2] += sexes(h.years < 1)
        h.step(p.food(h.month, h.standing))
    return at, out


if __name__ == "__main__":
    more = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])}
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(one, product((5, 10, 15), SEEDS, [more])))
    print("| held at | born | dead by November, males, females | dead November to May of those left, males, females | dead in the first year, males, females, all; lowest and highest seed |\n|" + "---|" * 5)
    for at in (5, 10, 15):
        runs = [o for a, o in got if a == at]
        r = np.sum(runs, 0)
        year = lambda o: 1 - o[..., 1] / o[..., 0] * o[..., 3] / o[..., 2]  # noqa: E731
        each = [year(o.sum(0)) for o in runs]
        s, w = 1 - r[:, 1] / r[:, 0], 1 - r[:, 3] / r[:, 2]
        print(f"| {at} | {r[:, 0].sum():.0f} | {s[0]:.2f}, {s[1]:.2f} | {w[0]:.2f}, {w[1]:.2f} | {year(r)[0]:.2f}, {year(r)[1]:.2f}, {year(r.sum(0)):.2f}; {min(each):.2f} to {max(each):.2f} |")
