"""The join to weald's ground layer. Skipped unless weald is there: uv run --with <weald checkout> pytest tests/test_weald.py"""
import sys
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("weald")
from wights import Herd
from wights.standin import AIR, Supply
from wights.start import founders

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from wealdground import BASE, WET, WealdSquare

STEADY = Supply(vary_growth=0.0, vary_air=0.0)


def test_ungrazed_months_match_wealds_own_run():
    from weald.bench.common import runner
    from weald.ground.synthetic import SyntheticGround

    g = SyntheticGround.sites([dict(t_mean=8.0, precip=1500.0)])
    g.site_fraction[...] = [0, 1 / 3, 0, 2 / 3, 0]
    g.class_overrides = {"base_status": np.array([[[0.5, 0.1, 0.5, 0.1, 0.5]]])}
    from weald.processes import ground_layer as gl

    run = runner("bins", g, seed_rain=0.0, ground_layer="simple")
    if "arrive" in gl.SCALAR:  # everything there from the start
        run.model.gl = {**run.model.gl, "arrive": np.ones_like(run.model.gl["arrive"])}
    t = run.ground_table(run.run(range(8), seed=1)[0])
    sq = WealdSquare(1000.0, supply=STEADY)
    for ground, cls in ((1, 1), (2, 3)):
        mine = np.stack([np.asarray(sq.start[(m + 1) % 12]["gl_live"])[3, ground] for m in range(12)], -1)
        np.testing.assert_allclose(mine, t["live"][0, 0, cls], rtol=0.02, atol=5)


def test_ungrazed_cells_follow_the_mean_year():
    sq = WealdSquare(1000.0, supply=STEADY)
    h = Herd(sq.land, sq.standing(5), 0, 5)
    for _ in range(12):
        h.step(sq.food(h.month, h.standing))
    # the herd spreads growth and loss over the days, weald takes them at once: live +4%, dead -8%
    np.testing.assert_allclose(h.standing, sq.standing(5), rtol=0.12, atol=2)


def test_grazed_ground_closes_and_stays_young():
    sq = WealdSquare(2000.0, supply=STEADY)
    h = Herd(sq.land, sq.standing(5), 0, 5)
    founders(h, 200)
    for _ in range(18):
        o = h.step(sq.food(h.month, h.standing))
        assert (h.stock >= 0).all()
    assert o.eaten.sum() > 0
    assert np.asarray(sq.gs["gl_age"])[..., 0, 0].mean() < np.asarray(sq.start[h.month % 12]["gl_age"])[3, 0, 0]


def test_bracken_arrives_stand_by_stand():
    from weald.processes import ground_layer as gl

    if "arrive" not in gl.SCALAR:
        pytest.skip("weald before 947e36f")
    sq = WealdSquare(5000.0, supply=STEADY, age=30)
    assert abs((sq.mix >= 2).mean() - (1 - 0.98**30)) < 0.02
    alone = lambda ground, mix: np.asarray(sq.start[10]["gl_live"])[mix, ground, sq.k[0]]
    assert alone(0, 1) > 1.5 * alone(0, 3)
