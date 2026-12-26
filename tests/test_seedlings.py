"""Weald's seedlings under our bites. Needs Rannoch's ground and WEALD=425a46a...: WEALD=... scripts/arena.sh -m pytest tests/test_seedlings.py"""

import json
from importlib.metadata import distribution

import numpy as np
import pytest

from wights import browse
pytest.importorskip("jax")
from wights.arena import HOME, SAME, Arena

have = json.loads(distribution("weald").read_text("direct_url.json") or "{}").get("vcs_info", {}).get("commit_id", "")
pytestmark = pytest.mark.skipif(have not in SAME or not (HOME / "rannoch-1-ground.npz").exists(), reason="needs a weald with seedlings, and Rannoch")


def grown(end, bitten, years=12):
    """The old wood stands and seeds itself; stems per ha that came to 1.3 m, by year and tree, and the arena at the end."""
    a, came = Arena("rannoch", 1, seedlings=end), []
    a.greet()
    for _ in range(years):
        came.append(a.wood.live(browse.effect(np.full((*a.dry.shape, len(a.wood.taxa)), bitten)))[a.dry].mean(0))
    return a, np.array(came)


def test_bites_hold_them():
    free, none = grown("hill", 0.0)
    held, few = grown("hill", 0.6)
    shut, zero = grown("hill", 1.0)
    on = free.wood.staged
    assert on.all()  # every kind waits
    assert zero[:, on].sum() == 0  # wholly bitten, none gets out
    assert none[:, on].sum() > few[:, on].sum()
    tall = lambda a: (a.wood.seedlings()[a.dry].mean(0)[on] * a.wood.heights).sum(-1) / a.wood.seedlings()[a.dry].mean(0)[on].sum(-1)  # noqa: E731
    some = shut.wood.seedlings()[shut.dry].mean(0)[on].sum(-1) > 0
    assert (tall(free) > tall(held))[some].all() and (tall(held) > tall(shut))[some].all()
    assert np.allclose(tall(shut)[some], 0.05)  # held, not shortened


def test_the_hidden_are_let_be():
    """Wholly bitten above 0.3 m: they come up to there as if no deer were, and stop where that year leaves them."""
    a = Arena("rannoch", 1, seedlings="lowland")
    a.wood.hidden = 0.3
    for _ in range(8):
        came = a.wood.live(browse.effect(np.full((*a.dry.shape, len(a.wood.taxa)), 1.0)))
    s = a.wood.seedlings()[a.dry].sum((0, 1))
    assert s[:4].min() > 0 and s[8:].sum() == 0 and came.sum() == 0  # the last hidden year may carry one 0.43 m


def test_quicker_in_the_lowland():
    a, hill = grown("hill", 0.0)
    _, low = grown("lowland", 0.0)
    birch = a.wood.taxa.index("birch")
    assert low[:, birch].cumsum()[-1] > hill[:, birch].cumsum()[-1]


def test_they_are_on_offer():
    a, _ = grown("hill", 0.0, 6)
    before = browse.offer(*a.wood.young(), 0.0)[a.dry].mean(0)
    a.greet()
    birch = a.wood.taxa.index("birch")
    more = a.offer[a.dry].mean(0) - before
    assert more[birch] > 0 and np.allclose(more[~a.wood.staged], 0)


def test_weight_joins_the_stem():
    """A seedling of 1.4 m weighs what a stem of 1 cm at that height does, within a fifth."""
    one = browse.seedlings_offer(np.array([[1.0]]), np.array([1.4]))[0]
    stem = browse.offer(np.array([[1.0]]), np.array([[1.0]]), np.array([[1.4]]))[0]
    assert abs(one / stem - 1) < 0.2
