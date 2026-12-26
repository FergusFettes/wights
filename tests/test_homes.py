import numpy as np

from wights import Herd
from wights.herd import Food, Land
from wights.homes import APART, TwoHomes
from wights.start import founders

N = (24, 24)


def herd():
    h = Herd(Land(250.0, np.zeros(N), np.ones(N, bool)), np.full((*N, 1), 2000.0), 1)
    founders(h, 60, seed=1)
    return h


def food(stock):
    return Food(("grass",), np.zeros((*N, 1)), np.zeros(1), np.array([-1]), np.array([0.6]), np.ones(1), 8.0)


def test_homes_turn_with_the_half_year_and_come_back():
    h, two = herd(), TwoHomes(APART["high"])
    h.month = 10
    two.month(h)
    h.a["hx"] += 300.0
    winter = h.a["hx"].copy()
    h.month = 16
    two.month(h)
    assert np.allclose(h.a["hx"], winter - 300)
    h.month = 22
    two.month(h)
    assert np.allclose(h.a["hx"], winter)


def test_no_further_apart_than_told_and_other_months_do_nothing():
    h, two = herd(), TwoHomes(1000.0)
    h.month = 10
    two.month(h)
    h.a["hx"] += 5000.0
    x = h.a["hx"].copy()
    h.month = 12
    two.month(h)
    assert (h.a["hx"] == x).all()
    h.month = 16
    two.month(h)
    assert np.allclose(x - h.a["hx"], 1000)


def test_winter_and_summer_homes_part_where_food_does():
    """Food in the west in summer and in the east in winter, a few places apart."""
    out = {}
    for name in ("one", "two"):
        h, two = herd(), TwoHomes(APART["high"])
        at = {0: [], 1: []}
        for t in range(12 * 6):
            winter = h.month % 12 in (10, 11, 0, 1, 2, 3)
            stock = np.full((*N, 1), 300.0)
            stock[:, N[1] // 2 :, 0] = 3000.0 if winter else 300.0
            stock[:, : N[1] // 2, 0] = 300.0 if winter else 3000.0
            h.put_stock(stock)
            if name == "two":
                two.month(h)
            h.step(food(stock))
            if t >= 24:
                at[winter].append(h.a["hx"].mean())
        out[name] = np.mean(at[1]) - np.mean(at[0])
    assert out["two"] > out["one"] + 200
