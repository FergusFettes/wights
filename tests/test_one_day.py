"""A day's biting is one day's, however many places it is taken in."""

import numpy as np

from wights import RED_DEER, Herd
from wights.herd import Food, Land


def most_eaten(one_day):
    land, stock = Land(100.0, np.ones((10, 10)), np.ones((10, 10), bool)), np.full((10, 10, 1), 1e5)
    h = Herd(land, stock, 1, 12, RED_DEER._replace(one_day=one_day, bite=30.0))
    h.add(np.zeros(50, int), np.full(50, 1500), 70.0, 0.10, np.random.default_rng(1).uniform(0, 1000, 50), np.random.default_rng(2).uniform(0, 1000, 50))
    w = (h.kg**0.75).sum()
    got = h.step(Food(("hay",), np.zeros((10, 10, 1)), np.zeros(1), np.array([-1]), np.full((10, 10, 1), 0.6), np.ones(1), 10.0))
    return got.eaten.sum() * 930 / 31 / w


def test_bite_is_the_most_in_a_day():
    assert most_eaten(1) <= 30.0 * 1.03
    assert most_eaten(1) > 25.0


def test_off_a_second_place_gives_a_second_day():
    assert most_eaten(0) > 45.0
