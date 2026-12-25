"""Leaf of bramble as a food."""

import numpy as np
import pytest

from wights import RED_DEER, Herd
from wights.bramble import ELSE, LEAF, Thicket, ready
from wights.herd import Food, Land
from wights.start import founders


def winter(way, grass=300.0, leaf=300.0, ready=1.0, month=1, bramble=2):
    """What of a month's food was bramble, for thirty hinds on 4 km2."""
    n = (20, 20)
    stock = np.stack([np.full(n, grass), np.full(n, leaf), np.full(n, 0.0)], -1)
    h = Herd(Land(100.0, np.zeros(n), np.ones(n, bool)), stock, 1, species=RED_DEER._replace(bramble=way))
    founders(h, 30, seed=1)
    h.month = month
    f = Food(("grass", "bramble", "dead"), np.zeros((*n, 3)), np.zeros(3), np.array([2, -1, -1]), np.array([0.5, 0.48, 0.3]), np.ones(3), 4.0, bramble=1 if bramble else -1, ready=ready)
    e = h.step(f).eaten.sum((0, 1))
    return e[1] / e.sum(), stock[..., 1].sum() - h.standing[..., 1].sum(), e[1] / h.ha


def test_off_it_is_left_alone():
    assert winter(0)[0] == 0


@pytest.mark.parametrize("way", [1, 2])
def test_what_is_eaten_is_gone(way):
    share, gone, eaten = winter(way)
    assert 0.2 < share < 0.8 and gone == pytest.approx(eaten)


def test_beside_grass_it_goes_by_how_much_there_is():
    few, even, much = (winter(2, 300.0, x)[0] for x in (60.0, 300.0, 1500.0))
    assert few < even < much and even == pytest.approx(0.5, abs=0.12)


def test_in_summer_it_is_nearly_left():
    assert winter(2, 1500.0, 300.0, ready=ELSE)[0] < 0.05
    assert ready(1) == 1 and ready(6) == ELSE


def test_leaf_and_cane_add_up_to_what_weald_holds():
    t, live = Thicket(), np.full((2, 2), 1000.0)
    leaf = t.standing(live).copy()
    assert (leaf == LEAF * 1000).all()
    left = t.bitten(live, leaf - 200.0)
    assert np.allclose(left, 800.0)
    grown, loss = t.month(left, np.full((2, 2), 100.0), np.full((2, 2), 90.0))
    assert np.allclose(grown, 50) and np.allclose(loss, 0.1) and np.allclose(t.leaf, (300 + 50) * 0.9)
    assert (t.bitten(left + 10, t.leaf) == left + 10).all()  # nothing eaten, nothing gone
