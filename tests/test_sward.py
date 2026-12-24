"""Live grass bitten out of a stand with dead in it."""

import numpy as np
import pytest

from wights import RED_DEER
from wights.engine import _sward


def shares(live, dead, sward=5.0):
    """Parts of a day's full biting that can be live and dead."""
    share, one = np.zeros((1, 3)), np.ones((1, 3))
    _sward(0, 3, (np.array([[live, dead, 500.0]]) * 1e6).astype(np.int64), share, one, np.array([1, -1, -1]), 2, -1, RED_DEER._replace(sward=sward), 1.0)
    return share[0] / RED_DEER.bite


def test_one_stand_gives_one_bite():
    s = shares(130.0, 920.0)
    assert s[:2].sum() == pytest.approx(1.0)
    assert s[0] == pytest.approx(650 / 1570)
    assert s[2] == 0  # heather is not its business


def test_without_dead_it_is_the_old_rule():
    s = RED_DEER
    assert shares(400.0, 0.0)[0] == pytest.approx((400 - s.leave) / (s.full - s.leave))


def test_nothing_stands_nothing_is_bitten():
    assert (shares(0.0, 0.0) == 0).all()
