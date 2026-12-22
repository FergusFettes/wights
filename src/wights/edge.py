"""Land beyond the edge: like this land, with a steady number of deer. Its young stags wander in as ours wander out."""

import numpy as np


def arrivals(herd, per_km2, two_year_stags=0.06):
    """Put down this month's arriving stags; call before each step. two_year_stags is their share of a herd, assumed."""
    s, m = herd.s, herd.month
    if m % 12 != int(s.leave_day % 365 / 30.4 + 5) % 12:
        return 0
    rng = np.random.default_rng([herd.seed, 5, m])
    ny, nx = herd.land.shape
    w, t = np.array([nx, ny]) * herd.land.size, 4 * s.leave_m
    n = rng.poisson(per_km2 * two_year_stags * np.prod(w + 2 * t) / 1e6)
    at = rng.random((n, 2)) * (w + 2 * t) - t
    far, turn = -s.leave_m * np.log(rng.random(n)), 2 * np.pi * rng.random(n)
    to = at + far[:, None] * np.stack([np.cos(turn), np.sin(turn)], 1)
    inside = lambda p: ((p >= 0) & (p < w)).all(1)
    to = to[~inside(at) & inside(to)]
    c = (to // herd.land.size).astype(int)
    to = to[np.asarray(herd.land.walkable)[c[:, 1], c[:, 0]]]
    if len(to):
        herd.add(np.ones(len(to), int), int(s.leave_day) + 61, 67.0, 0.08, to[:, 0], to[:, 1])
    return len(to)
