"""What a day gives on thin grass."""

import numpy as np
import pytest

from wights import RED_DEER
from wights.engine import _bitten, _thin

STANDS = (50, 100, 200, 400, 700)


@pytest.mark.parametrize("how, told", [(dict(thin=1), (13, 24, 39, 59, 74)), (dict(thin=2), (13, 26, 47, 76, 95)), (dict(thin=3), (4, 7, 15, 29, 51))])
def test_the_three_curves_are_those_of_the_page(how, told):
    s = RED_DEER._replace(**how)
    assert [115 * _bitten(s, float(b), s.half_live) for b in STANDS] == pytest.approx(told, abs=1.0)


def eaten(live, dead, s):
    """g dry a day from live and dead, heather and twigs beside."""
    share, per_gut = np.ones((1, 4)), np.array([[60.0, 50.0, 55.0, 50.0]])
    _thin(0, 4, (np.array([[live, dead, 900.0, 5.0]]) * 1e6).astype(np.int64), share, per_gut, np.array([1, -1, -1, -1]), 2, 3, s, 1.0, np.ones((1, 4)))
    assert share[0, 2] == share[0, 3] == 1
    return share[0, :2] * per_gut[0, :2] / s.bite


def test_a_stand_told_in_two_parts_gives_no_more_than_the_whole():
    s = RED_DEER._replace(thin=1, half_dead=385.0)
    assert eaten(100.0, 300.0, s).sum() == pytest.approx(eaten(400.0, 0.0, s).sum()) == pytest.approx(400 / 785)
    live, dead = eaten(100.0, 300.0, s)
    assert live / dead > 1 / 3  # still picked above what stands
    assert (eaten(0.0, 0.0, s) == 0).all() or eaten(0.0, 0.0, s).sum() == 2  # nothing stands: left as it was told before
