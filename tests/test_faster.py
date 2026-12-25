"""What was made faster answers as the old way did."""

import numpy as np
import pytest
from old_ways import old_over, old_split, old_sward

from wights import RED_DEER, browse, engine
from wights.engine import _sward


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


def test_grass_as_one_sward_is_the_same_as_before():
    rng, K, C = np.random.default_rng(3), 5, 4000
    into, s = np.array([1, -1, -1, 1, -1]), RED_DEER
    stock = (rng.random((C, K)) * 900e6 * (rng.random((C, K)) < 0.7)).astype(np.int64)
    per_gut, digest, over = 40 + 30 * rng.random((C, K)), 0.3 + 0.4 * rng.random((C, K)), 0.2 + rng.random((C, K))
    worth = np.round(per_gut * digest * 0.0157, 1)  # with equals among them
    got = []
    for rule in (_sward, old_sward):
        share, w, order, part = np.ones((C, K)), worth.copy(), np.argsort(-worth, axis=1, kind="stable"), np.zeros((C, K))
        first = [rule(c, K, stock, share, w, order, per_gut, digest, part, into, 2, 4, s, 6.25, 3.0, over) for c in range(C)]
        got.append((np.array(first), share, w, order, part))
    assert all((a == b).all() for a, b in zip(*got)) and (stock[:, [0, 1, 3]].sum(1) == 0).any()


@pytest.mark.parametrize("choice", [browse.SCOTTISH, browse.HAINICH])
def test_bites_are_shared_out_as_sixty_halvings_did(choice):
    rng, n = np.random.default_rng(5), 20000
    choice = np.array(list(choice.values()))
    offer = 50 * rng.random((n, 16)) ** 3 * (rng.random((n, 16)) < 0.35)
    part = np.concatenate([10 ** rng.uniform(-9, 0, n // 2), 1 - 10 ** rng.uniform(-6, 0, n // 2 - 3), [0.0, 1.0, 1.2]])
    want = part * offer.sum(-1)
    assert np.abs(browse.split(want, offer, choice) - old_split(want, offer, choice)).max() < 1e-10
