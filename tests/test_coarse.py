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


def test_water_is_swum_by_chance_gone_round_or_drowned_in():
    from wights.coarse import FINE, water

    dry = np.ones((20 * FINE, 20 * FINE), bool)
    dry[:, 100:105] = False  # a strait of 500 m
    assert water(dry, 9.55, 5.0, 10.95, 5.0, 3000.0) == pytest.approx(500, abs=60)
    assert water(dry, 3.0, 5.0, 4.0, 5.0, 3000.0) == 0
    assert water(dry, 9.55, 5.0, 10.25, 5.0, 3000.0) == -1
    dry[52, 100:105] = True  # a neck of land 200 m off
    assert water(dry, 9.55, 5.0, 10.95, 5.0, 3000.0) == 0


def test_a_strait_holds_back_and_no_home_is_wet(rates):
    from wights.coarse import FINE

    dry = np.ones((20 * FINE, 20 * FINE), bool)
    dry[:, 100:105] = False
    over = {}
    for name, swim in {"unseen": None, "swum": (0.38, 0.21, 1.3, 1.0, 0.005, 3000.0), "drowning": (0.38, 0.21, 1.3, 1.0, 50.0, 3000.0)}.items():
        rng = np.random.default_rng(0)
        c = Coarse(rng.integers(0, 2, 2000), rng.integers(0, 10, 2000), rng.uniform(5, 9.9, 2000), rng.uniform(0, 20, 2000), np.full((20, 20), 20.0), rates, seed=1, dry=None if swim is None else dry, swim=swim)
        swam = np.zeros(4, int)
        for _ in range(15):
            c.step()
            swam += c.swam
        x, y = c.deer[3], c.deer[4]
        over[name] = (x > 10.5).sum()
        if swim:
            assert dry[(y * FINE).astype(int), (x * FINE).astype(int)].all()
            assert swam[:2].sum() > 0
    assert over["unseen"] > over["swum"] > over["drowning"] >= 0


def test_as_many_leave_as_were_marked_leaving_and_as_far(rates):
    from wights.coarse import LEAVING

    n, still = 40_000, rates._replace(live=np.tile([30.0, 0, 0], (10, 1)), pull=np.zeros((3, 2)), wander=np.zeros((3, 1, 2)), leave=1e-6)
    for full, stags in ((0.0, 0.82), (1.0, 0.33)):
        rng = np.random.default_rng(0)
        sex = np.arange(n) % 2
        c = Coarse(sex, np.ones(n), 500 + rng.random(n), 500 + rng.random(n), np.full((1000, 1000), 1e9 if full == 0 else 20.0), still, seed=2, leaving=LEAVING["working"]._replace(dies=0.0))
        c.step()
        order = np.argsort(c.deer[0])
        far = np.hypot(c.deer[3][order] - 500.5, c.deer[4][order] - 500.5)
        for s, share in ((0, 0.10), (1, stags)):
            assert (far[sex == s] > 5).mean() == pytest.approx(share, abs=0.015)
        assert far[(sex == 1) & (far > 5)].mean() == pytest.approx(26 if full == 0 else 37, rel=0.05)
