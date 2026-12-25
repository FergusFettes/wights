"""Live and dead grass eaten as one stand."""

from dataclasses import replace

import numpy as np
import pytest

from wights import RED_DEER, Herd
from wights.engine import _heath, _sward, under_snow
from wights.standin import Square
from wights.start import founders


def stand(live, dead, sward=3.0):
    """A full day's biting in shares of the gut, what a gut of it is worth, and the kinds' shares of that gut."""
    K = 3
    share, worth, order, part = np.ones((1, K)), np.ones((1, K)), np.zeros((1, K), np.int64), np.zeros((1, K))
    per_gut, digest = np.array([[60.0, 50.0, 55.0]]), np.array([[0.6, 0.38, 0.45]])
    s = RED_DEER._replace(sward=sward)
    first = _sward(0, K, (np.array([[live, dead, 500.0]]) * 1e6).astype(np.int64), share, worth, order, per_gut, digest, part, np.array([1, -1, -1]), 2, -1, s, 1.0, sward, np.ones((1, K)))
    return first, share[0], worth[0], part[0], per_gut[0], digest[0]


def test_every_mouthful_holds_live_and_dead():
    first, share, worth, part, per_gut, digest = stand(130.0, 920.0)
    grams = part * per_gut
    assert first == 0 and part.sum() == pytest.approx(1.0)
    assert grams[0] / grams.sum() == pytest.approx(390 / 1310)  # 0.30 live, of 0.12 standing
    assert share[0] * grams.sum() == pytest.approx(RED_DEER.bite)  # over 920 kg stands, so a full day's biting
    assert worth[0] == pytest.approx((grams * digest).sum() * RED_DEER.me * 1e-3)
    assert (share[2], worth[2]) == (1, 1) and share[1] == 0  # heather is not its business; dead alone is not on offer


def test_without_dead_it_is_the_old_rule():
    s = RED_DEER
    _, share, _, part, per_gut, _ = stand(400.0, 0.0)
    assert part.tolist() == [1, 0, 0]
    assert share[0] == pytest.approx(s.bite / per_gut[0] * (400 - s.leave) / (s.full - s.leave))


def test_nothing_stands_nothing_is_bitten():
    assert (stand(0.0, 0.0)[1][:2] == 0).all()


def test_a_herd_eats_dead_with_the_live():
    def dead_share(sward):
        sq = Square(3000.0, 100.0, 1)
        h = Herd(sq.land, sq.standing(0), 1, species=RED_DEER._replace(one_day=1, sward=sward))
        founders(h, 60, seed=1)
        e = sum(h.step(sq.food(h.month, h.standing)).eaten.sum((0, 1)) for _ in range(3))
        assert h.stock.min() >= 0
        return e[1] / e[:2].sum()

    assert dead_share(3.0) > max(0.2, 2 * dead_share(0.0))
    assert dead_share(3.0) > dead_share(10.0)


def test_a_heath_day_shares_by_worth():
    share, worth, fill = np.array([[1.0, 0, 0], [0, 0, 1.0]]), np.array([[0.4, 0, 0], [0, 0, 0.3]]), np.zeros((2, 3))
    _heath(0, 1, share, worth, fill, 1.0, 0, 2)
    assert fill[1, 2] == pytest.approx(3 / 7) and fill[0, 0] == pytest.approx(4 / 7)
    _heath(0, 1, share * [0.3, 0, 1], worth, fill, 1.0, 0, 2)  # little grass can be bitten: heather fills the rest
    assert fill.sum() == pytest.approx(1.0)


def test_thinness_does_not_take_upkeep_under_the_floor():
    def kept(least):
        sq = Square(3000.0, 100.0, 1)
        h = Herd(sq.land, sq.standing(0), 1, species=RED_DEER._replace(keep_winter=0.35, keep_least=least))
        founders(h, 60, seed=1)
        h.a["fat"][:] = 0
        h.step(sq.food(h.month, h.standing))
        return h.books()["keep"]

    assert kept(0.30) > 1.05 * kept(0.0) and kept(1e-9) == kept(0.0)


def test_heather_is_eaten_in_winter_and_not_in_june():
    sq = Square(3000.0, 100.0, 1)
    h = Herd(sq.land, sq.standing(0), 1, species=RED_DEER._replace(one_day=1, sward=3.0, sward_june=8.0, heath_days=1.0, keep_winter=0.35, keep_least=0.30))
    founders(h, 60, seed=1)
    e = [h.step(sq.food(h.month, h.standing)).eaten.sum((0, 1)) for _ in range(7)]
    heather = [x[2] / x.sum() for x in e]
    assert heather[0] > 0.2 and heather[6] < 0.1


def test_more_calves_die_where_hinds_are_many():
    def lost(at, n):
        sq = Square(3000.0, 100.0, 1)
        h = Herd(sq.land, sq.standing(5), 1, 5, RED_DEER._replace(frail=0.002, frail_at=at, breed=0.0))
        founders(h, n, 1, 0.9)
        for _ in range(18):  # to the December of the first calves
            h.step(sq.food(h.month, h.standing))
        young = h.a["ident"][h.years < 1]
        for _ in range(5):
            h.step(sq.food(h.month, h.standing))
        return 1 - np.isin(young, h.a["ident"]).mean()

    few, many = lost(10.0, 40), lost(10.0, 160)
    assert many > 1.5 * few and many > lost(0.0, 160)


def test_males_may_grow_more_slowly():
    def grown(m):
        sq = Square(1000.0, 100.0, 1)
        h = Herd(sq.land, sq.standing(5), 1, 5, RED_DEER._replace(grow_m=m))
        h.add([0, 1], 365, 50, 0.08, np.full(2, 500.0), np.full(2, 500.0))
        for _ in range(4):
            h.step(sq.food(h.month, h.standing))
        return h.kg

    a, b = grown(1.0), grown(0.5)
    assert b[1] < a[1] - 2 and abs(b[0] - a[0]) < 1


def test_snow_slows_grazing_and_leaves_shrub_tops():
    s = RED_DEER
    assert under_snow(s, 0.0, 0.0) == 1.0
    assert under_snow(s, 10.0, 0.0) == pytest.approx(0.74, abs=0.01) and under_snow(s, 20.0, 0.0) == pytest.approx(0.60, abs=0.03)
    assert 0 < under_snow(s, 60.0, 0.0) < 0.01
    assert under_snow(s, 10.0, 0.0) < under_snow(s, 10.0, 25.0) < 1.0
    assert under_snow(s, 60.0, 25.0) == under_snow(s, 60.0, 0.0)


@pytest.mark.parametrize("deep", [0.0, 60.0])
def test_deep_snow_shuts_the_grass(deep):
    sq = Square(1000.0, 100.0, 1)
    h = Herd(sq.land, sq.standing(1), 1, 1, RED_DEER)
    founders(h, 10, 1)
    food = sq.food(1, h.standing)
    bare = h.step(food).eaten.sum((0, 1))
    h = Herd(sq.land, sq.standing(1), 1, 1, RED_DEER)
    founders(h, 10, 1)
    ate = h.step(replace(food, snow=np.full(28, deep))).eaten.sum((0, 1))
    if deep == 0:
        assert (ate == bare).all()
    else:
        assert ate[0] + ate[1] < 0.05 * (bare[0] + bare[1])


def test_where_no_grass_stands_heather_comes_first():
    """Two places, no grass at the one: its heather must be weighed against the other's food, not wait behind grass that is not there."""
    K, s = 3, RED_DEER._replace(sward=3.0)
    per_gut, digest, worth = np.tile([60.0, 50.0, 55.0], (1, 1)), np.array([[0.6, 0.38, 0.45]]), np.array([[0.6, 0.3, 0.4]])
    share, order, part = np.ones((1, K)), np.argsort(-worth), np.zeros((1, K))
    assert order[0, 0] == 0
    _sward(0, K, (np.array([[0.0, 0.0, 500.0]]) * 1e6).astype(np.int64), share, worth, order, per_gut, digest, part, np.array([1, -1, -1]), 2, -1, s, 1.0, 3.0, np.ones((1, K)))
    assert order[0, 0] == 2 and worth[0, 2] == 0.4
