"""What was made faster answers as the old way did."""

import numpy as np
from old_ways import old_over

from wights import engine


def test_ways_over_water_are_the_same_as_before():
    n, rng = 60, np.random.default_rng(2)
    wet = np.where(rng.random((n, n)) < 0.08, 40.0, 0.0)  # pools
    wet[np.arange(n), (30 + 6 * np.sin(np.arange(n) / 7)).astype(int)] = 60.0  # a slanting river with gaps at its bends
    wet[45, :] = 90.0
    wet[10:20, 5:12], wet[13:16, 7:10] = 300.0, 0.0  # an island in a lake
    wet = wet.ravel()
    bank, dry = engine.banks(wet, n, n), np.flatnonzero(wet == 0)
    a, b = rng.choice(dry, 6000), rng.choice(dry, 6000)
    near = a + rng.integers(-9, 10, 6000) * n + rng.integers(-9, 10, 6000)
    b = np.where((near >= 0) & (near < n * n) & (wet[near.clip(0, n * n - 1)] == 0), near, b)
    a[:50] = np.flatnonzero(wet > 0)[:50]  # a deer whose ground was flooded under it
    apart = 0
    for detour in (0.0, 1500.0, 3000.0):
        for i, j in zip(a, b):
            new = engine.over(wet, n, n, 100.0, i, j, detour, bank)
            assert new == old_over(wet, n, n, 100.0, i, j, detour)
            apart += bank[i] != bank[j] and new > 0
    assert apart > 1000
