"""Forecast of heather in the diet near Killin, by month, from the ground and the numbers of animals alone (docs/predictions.md 70)."""

from concurrent.futures import ProcessPoolExecutor
from itertools import product

import heather_mix
import numpy as np
from heather_mix import hill

# grassland, heath; the rest wet. Winter hill (Boreland), summer hill (Fionn Ghleann). Sheep counted as 0.6 deer
heather_mix.GROUNDS |= {"winter": ((700, 1300), (900, 1300)), "summer": ((700, 1300), (1800, 200))}
HILLS = {"winter": ((0.43, 0.355), (11, 0, 1, 2), 34, 10), "summer": ((0.565, 0.105), (5, 6, 7, 8), 98, 4)}
BODIES = (0, 3, 8, 12, 22, 31)


def one(job):
    name, mix, body = job
    shares, months, n, first = HILLS[name]
    run = tuple((first + i) % 12 for i in range(6))
    return job, [hill(body, name, mix, shares, run[: i + 1], n, 1, only=run[i]) for i in range(6) if run[i] in months]


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        got = list(pool.map(one, product(HILLS, (0.0, 2.0, 4.0), BODIES)))
    for name, mix in product(HILLS, (0.0, 2.0, 4.0)):
        d = np.array([x for j, x in got if j[:2] == (name, mix)])[:, :, 2]
        print(name, "mix", mix, "heather by month", np.round(np.nanmean(d, 0), 2), "mean", round(float(np.nanmean(d)), 2), "bodies", np.round(np.nanmin(d.mean(1)), 2), np.round(np.nanmax(d.mean(1)), 2))
