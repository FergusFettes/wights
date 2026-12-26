"""Air and snow by place."""

import numpy as np
import pytest

from wights import RED_DEER, Herd, snow
from wights.herd import Food, Land
from wights.start import founders

N = (20, 20)


def live(air, lies=(), months=2, body=RED_DEER):
    stock = np.stack([np.full(N, 900.0), np.full(N, 0.0)], -1)
    h = Herd(Land(100.0, np.zeros(N), np.ones(N, bool)), stock, 1, species=body)
    founders(h, 40, seed=1)
    seen = np.zeros(N)
    for _ in range(months):
        m = h.step(Food(("grass", "dead"), np.zeros((*N, 2)), np.zeros(2), np.array([1, -1]), np.array([0.5, 0.3]), np.ones(2), air, snow=lies))
        seen += m.presence
    return h, seen


def test_one_air_everywhere_is_the_old_way_near_to_the_grain():
    a, b = live(-8.0)[0], live(np.full(N, -8.0))[0]
    assert a.n == b.n and np.allclose(np.sort(a.kg), np.sort(b.kg), rtol=1e-3)
    assert live(3.0, np.full(31, 12.0))[0].digest() == live(3.0, np.full((*N, 31), 12.0))[0].digest()


def test_deer_go_where_it_is_warmer_and_where_less_snow_lies():
    cold, deep = np.zeros(N), np.zeros((*N, 31))
    cold[:, :10], deep[:, :10] = -25.0, 30.0
    for seen in (live(cold)[1], live(3.0, deep)[1]):
        assert seen[:, 10:].sum() > 1.2 * seen[:, :10].sum()


def test_snow_lies_deeper_in_the_cold_and_melts_away():
    pack, tas = np.zeros(2), np.array([-2.0, 4.0])
    rng = np.random.default_rng(1)
    pack, deep = snow.month(pack, tas, np.array([200.0, 200.0]), 31, rng)
    assert deep[0].mean() > 10 * max(deep[1].mean(), 0.1) and pack[0] < 200
    pack, deep = snow.month(pack, tas + 12, np.zeros(2), 30, rng)
    assert (pack == 0).all() and deep[0, -1] == 0


def test_days_keep_the_months_mean():
    x = snow.days(31, np.random.default_rng(2))
    assert x.mean() == pytest.approx(0, abs=1e-9) and x.std() == pytest.approx(snow.SPREAD)
