"""The 1 km form: whole animals, keyed chance, and no calves without a stag."""

import numpy as np
import pytest

from wights.coarse import Coarse, Rates


@pytest.fixture
def rates():
    live = np.tile([3.0, -0.2, -0.2], (10, 1))
    return Rates(live, np.tile([0.5, -0.1, -0.2], (5, 1)), np.zeros((3, 15)), 0.1, np.full((3, 2), 0.1), np.random.default_rng(0).normal(0, 0.2, (3, 50, 2)), 3.0, 4, np.full(4, 20.0))


def herd(rates, n=300, sexes=2, **kw):
    g = np.random.default_rng(1)
    return Coarse(np.arange(n) % sexes, g.integers(2, 9, n), g.uniform(0, 8, n), g.uniform(0, 8, n), np.full((8, 8), 20.0), rates, **kw)


def test_same_seed_same_deer_in_any_order(rates):
    a, b = herd(rates), herd(rates)
    turn = np.random.default_rng(2).permutation(b.n)
    b.deer = tuple(q[turn] for q in b.deer)
    for _ in range(15):
        a.step()
        b.step()
    i, j = np.argsort(a.deer[0]), np.argsort(b.deer[0])
    assert all((p[i] == q[j]).all() for p, q in zip(a.deer, b.deer))
    assert len(np.unique(a.deer[0])) == a.n > 300


def test_no_calf_without_a_stag(rates):
    c = herd(rates, sexes=1)
    n = c.n
    for _ in range(5):
        c.step()
        assert c.n <= n and (c.deer[2] > 2).all()
        n = c.n


def test_nobody_on_water(rates):
    c = herd(rates)
    c.room[:, 4] = 0
    keep = c.deer[3].astype(int) != 4
    c.deer = tuple(q[keep] for q in c.deer)
    for _ in range(20):
        c.step()
    assert c.n and not (c.deer[3].astype(int) == 4).any()


def test_places_share_their_years_as_the_record_does():
    from wights.coarse import Sharing, rank

    rng = np.random.default_rng(0)
    one, two = rng.standard_normal((2, 60))
    seen = np.stack([one, 0.6 * one + 0.8 * two], -1)[:, None, :]  # two blocks, 0.6 alike or near it
    s = Sharing(seen, (1, 2))
    z = np.array([s.year(3, y, 0)[0] for y in range(4000)])
    a, b = seen[:, 0].T
    assert np.allclose(z.std(0), 1, atol=0.04)
    assert abs(np.corrcoef(z.T)[0, 1] - (a @ b) / np.sqrt((a @ a) * (b @ b))) < 0.03
    assert not np.allclose(s.year(3, 5, 0), s.year(3, 5, 1))
    got = np.bincount(rank(z[:, :1], 10).ravel(), minlength=10) / len(z)
    assert np.abs(got - 0.1).max() < 0.02
