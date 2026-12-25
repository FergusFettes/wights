"""uv run --with "weald @ git+file://weald@e6bec75" pytest tests/test_wealdplants.py"""

import numpy as np
import pytest

pytest.importorskip("weald")
from wights import Herd
from wights.standin import AIR, Supply
from wights.start import founders
from wights.wealdplants import HEATHER, WealdPlants

PLACE = {"side": 1000.0, "settle": 15}
MEAN = {(y, m): AIR[m] for y in range(5) for m in range(12)}


def test_an_ungrazed_month_ends_alike_in_both_engines():
    sq = WealdPlants(**PLACE, weather=MEAN)
    h = Herd(sq.land, sq.standing(5), 0, 5)
    for _ in range(12):
        h.step(sq.food(h.month, h.standing))
        np.testing.assert_allclose(h.standing.sum((0, 1)), sq.standing(h.month).sum((0, 1)), rtol=0.03, atol=100 * 10)


def test_what_is_eaten_is_gone_from_wealds_plants():
    left = []
    for deer in (0, 25):
        sq = WealdPlants(**PLACE, weather=MEAN)
        h = Herd(sq.land, sq.standing(5), 0, 5)
        if deer:
            founders(h, deer, 0)
        ate = 0.0
        for _ in range(9):
            ate += h.step(sq.food(h.month, h.standing)).eaten.sum()
        left.append(sum(x.sum() for x in sq._held()))
    assert ate > 0 and 0.3 * ate < left[0] - left[1] < 1.5 * ate


def test_a_poor_year_grows_less():
    grown = []
    for vary in (0.0, 0.5):
        sq = WealdPlants(**PLACE, weather=MEAN, supply=Supply(vary_growth=vary, warmth=0.0))
        much = sq.much(0)
        grown.append(sq.food(5, sq.standing(5)).growth[..., 0].sum() / much)
    assert much != 1.0
    np.testing.assert_allclose(grown[1], grown[0], rtol=1e-6)


def test_a_plant_number_changed_by_name_reaches_the_ground():
    plain, more = (WealdPlants(**PLACE, weather=MEAN, traits=t).standing(5).mean((0, 1)) for t in (None, HEATHER))
    assert more[2] > 1.5 * plain[2] and plain[0] > 0


def test_measured_heather_stands_on_heath_and_not_on_greens():
    on = []
    for stand in (0.0, 1.0):
        sq = WealdPlants(**PLACE, weather=MEAN, supply=Supply(stand=stand))
        on.append(np.asarray(sq.state["gl_live"])[..., sq.shrub].mean((0, 1)))
    print(np.round(on), sq.frac.mean((0, 1)))
    assert on[1][1] > 2 * on[0][1]
    assert on[1][0] < 0.15 * on[0][0]
