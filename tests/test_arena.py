"""scripts/arena.sh -m pytest tests/test_arena.py, with rannoch 1 kept"""

import numpy as np
import pytest

pytest.importorskip("weald")
from wights import arena as home
from wights.arena import BROWSE, HOME, Arena, arena

if not (HOME / "rannoch-1-high.npz").exists():
    pytest.skip("no kept place", allow_module_level=True)


def same(a, b):
    a, b = a.state(), b.state()
    assert a.keys() == b.keys()
    return all(np.array_equal(a[k], b[k], equal_nan=a[k].dtype.kind == "f") for k in a)


def test_stopped_and_gone_on_with_is_the_same_to_the_bit():
    a, b = arena("rannoch"), arena("rannoch")
    a.year(5), b.year(5)
    c = arena("rannoch")
    c.load(b.state())
    a.year(5), c.year(5)
    assert same(a, c)


def test_what_is_bitten_is_what_was_eaten_and_the_trees_feel_it():
    a, still = arena("rannoch"), arena("rannoch", wood=False)
    was = np.asarray(still.wood.state["n"]).copy()
    a.year(5), still.year(5)
    eaten = (a.offer * a.took["browse_lost"]).sum(-1)
    np.testing.assert_allclose(eaten, np.minimum(a.eaten, a.offer.sum(-1)), rtol=1e-3, atol=1e-3)
    assert a.eaten.sum() > 0 and a.took["est_scale"].min() < 1
    assert np.array_equal(was, still.wood.state["n"]) and not np.array_equal(was, a.wood.state["n"])


def test_no_deer_no_bite():
    a = arena("rannoch")
    a.herd.reorder(np.empty(0, int))
    r = a.year()
    assert r["eaten"] == 0 and (a.took["est_scale"] == 1).all() and r["deer"] == 0


def test_the_food_is_five_kinds_and_the_deer_eat_young_trees():
    a = arena("rannoch", "low")
    out = a.month()
    assert out.eaten.shape[-1] == BROWSE + 1 and out.eaten[..., BROWSE].sum() > 0


def test_a_herd_settled_by_other_code_is_refused(monkeypatch):
    monkeypatch.setattr(home, "_code", lambda: "other")
    with pytest.raises(ValueError, match="other code"):
        arena("rannoch")


def test_a_place_grown_by_another_weald_is_refused(monkeypatch):
    class Other:
        read_text = staticmethod(lambda _: '{"vcs_info": {"commit_id": "0000000"}}')

    monkeypatch.setattr(home, "distribution", lambda _: Other)
    with pytest.raises(ValueError, match="grown by weald"):
        Arena("rannoch")
