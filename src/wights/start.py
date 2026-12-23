"""Founders: a plausible herd to begin with."""

import numpy as np

from .engine import built
from .herd import Herd


def founders(herd: Herd, n: int, seed=0, females=0.55):
    """n animals of mixed age, spread over walkable ground, at autumn-like weights."""
    rng = np.random.default_rng([seed, 3])
    ny, nx = herd.land.shape
    ok = np.flatnonzero(np.asarray(herd.land.walkable).ravel())
    c = rng.choice(ok, n)
    size = herd.land.size
    sex = (rng.random(n) >= females).astype(int)
    age = np.minimum(rng.geometric(0.16, n), 14)
    # Weights by age: Mitchell et al. 1977 table 8, carcase / 0.7.
    hind = np.interp(age, [1, 2, 3, 5], [51, 67, 72, 76])
    stag = np.interp(age, [1, 2, 3, 4, 6], [54, 70, 95, 105, 117])
    months = (herd.month % 12 - 5) % 12  # since June
    big = np.array([built(herd.s, herd.seed, herd.next_id + i) for i in range(n)])
    herd.add(sex, age * 365 + months * 30, np.where(sex == 1, stag, hind) * big, 0.08, (c % nx + rng.random(n)) * size, (c // nx + rng.random(n)) * size)
