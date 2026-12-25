import numpy as np
import pytest

from wights import Herd, graze
from wights.herd import Land
from wights.pasture import Pasture
from wights.start import founders


def ground(deer=0, month=0, n=20):
    land = Land(100.0, np.zeros((n, n)), np.ones((n, n), bool))
    p = Pasture(land, 0.4, 0.4, 0.2, seed=1)
    h = Herd(land, p.standing(month), 1, month)
    if deer:
        founders(h, deer, seed=1)
    return p, h


def test_no_sheep_change_nothing():
    _, h = ground(20)
    before = h.digest()
    g = graze(h, 0)
    assert h.digest() == before and g.eaten.sum() == 0 and g.short == 0


def test_a_flock_eats_what_it_should_and_it_is_gone():
    _, h = ground(month=6)
    before = h.standing.sum() * h.ha
    g = graze(h, 50, lambs=1.0)
    want = 50 * 4 * 31 * (1.4 + 0.73)
    np.testing.assert_allclose([g.eaten.sum() + g.short, before - h.standing.sum() * h.ha], [want, g.eaten.sum()], rtol=1e-6)
    assert g.short < 1 and h.food_book[2].sum() == pytest.approx(g.eaten.sum() * 1e6)
    assert g.eaten[..., 1].sum() < 1e-6 and g.eaten[..., 3].sum() == 0  # no dead grass in July, no browse


def test_dead_grass_in_winter_and_more_heather_where_grass_is_short():
    _, h = ground(month=0)
    stock = h.standing.copy()
    stock[...] = [100, 900, 3000, 50]
    h.put_stock(stock)
    long = graze(h, 20).eaten.sum((0, 1))
    stock[...] = [50, 200, 3000, 50]
    h.put_stock(stock)
    short = graze(h, 20).eaten.sum((0, 1))
    assert long[1] > long[0] > 0
    np.testing.assert_allclose([long[2] / long.sum(), short[2] / short.sum()], [0.04, 0.60], atol=0.01)


def test_too_many_leave_what_cannot_be_bitten_and_say_what_they_lacked():
    _, h = ground(month=1)
    g = graze(h, 20_000)
    s = h.standing[..., :3]
    assert g.short > 0 and (s >= 0).all() and (s <= 20.001).all()


def test_they_stay_where_they_are_put_and_off_water():
    _, h = ground(month=6)
    h.land.walkable[:, :5] = False
    where = np.zeros((20, 20))
    where[:, :10] = 40
    g = graze(h, where).eaten.sum(-1)
    assert g[:, :5].sum() == 0 and g[:, 10:].sum() == 0 and g[:, 5:10].min() > 0
    assert graze(h, 40).eaten[:, :5].sum() == 0


def test_deer_beside_sheep_are_leaner_by_autumn():
    kg = []
    for ewes in (0, 150):
        p, h = ground(40)
        for _ in range(10):
            graze(h, ewes)
            h.step(p.food(h.month, h.standing))
        kg.append(h.body_joules() / h.n)
    assert kg[1] < kg[0]


def test_fewer_than_none_is_refused():
    with pytest.raises(ValueError):
        graze(ground()[1], -1)


def test_twigs_are_left_alone_unless_told():
    from wights import RED_DEER, Herd
    from wights.standin import Square

    sq = Square(side=2000.0, size=250.0, seed=0)
    h = Herd(sq.land, sq.standing(0), 0, species=RED_DEER)
    k = sq.food(0, sq.standing(0)).names.index("browse")
    stood = h.standing[..., k].sum()
    assert graze(h, 50).eaten[..., k].sum() == 0 and h.standing[..., k].sum() == stood
    g = graze(h, 50, twig=1.0)
    assert g.eaten[..., k].sum() > 0 and g.short < 1
    assert abs((stood - h.standing[..., k].sum()) * h.ha - g.eaten[..., k].sum()) < 1
