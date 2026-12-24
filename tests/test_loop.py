"""The example of docs/loop.md on a toy wood: three kinds of tree, five sizes, nothing of any real grower."""

import re
from pathlib import Path

import numpy as np
import pytest

from wights import browse

code = {}
exec(re.search(r"```python\n(.*?)```", (Path(__file__).parents[1] / "docs/loop.md").read_text(), re.S).group(1), code)
DBH, HEIGHT = np.array([1.2, 2.0, 3.5, 6.0, 12.0]), np.array([1.6, 2.4, 4.0, 6.5, 11.0])
N, RECRUITS = 12, np.full((12, 12, 3), 100.0)


def grow(stems, effect):
    """A year: a fifth of each class moves up, 3 % die, recruits come in; held down, killed and lost as told."""
    low = (HEIGHT < browse.REACH)[None, None, None]
    up = 0.2 * stems * (1 - effect["browse_lost"][..., None] * low)
    up[..., -1] = 0
    out = (stems - up) * (1 - effect["browsed"][..., None] * low) * 0.97
    out[..., 1:] += up[..., :-1]
    out[..., 0] += RECRUITS * effect["est_scale"]
    return out


NONE = dict(browse_lost=np.zeros((N, N, 3)), browsed=np.zeros((N, N, 3)), est_scale=np.ones((N, N, 3)))


def live(deer, years=6, start=None):
    pasture, herd, stems = start or (*code["begin"](N, N, 100.0, deer), np.full((N, N, 3, 5), 200.0))
    dbh, height = np.broadcast_to(DBH, stems.shape), np.broadcast_to(HEIGHT, stems.shape)
    for _ in range(years):
        crowns = np.clip((stems * 0.02 * DBH**1.5).sum((2, 3)) / 1e4 * 5, 0, 0.9)
        effect, eaten, offer = code["deer_year"](pasture, herd, stems, dbh, height, RECRUITS, crowns)
        share = effect["browse_lost"]
        whole = share.min(-1) < 0.999
        assert np.allclose((share * offer).sum(-1)[whole], eaten[whole], rtol=1e-6, atol=1e-6)
        stems = grow(stems, effect)
    return pasture, herd, stems


def test_no_deer_leaves_the_trees_alone():
    alone = np.full((N, N, 3, 5), 200.0)
    for _ in range(6):
        alone = grow(alone, NONE)
    assert np.array_equal(live(0)[2], alone)


def test_more_deer_fewer_small_trees_of_every_kind():
    past = [live(n)[2][..., 1:3].sum((0, 1, 3)) for n in (0, 8, 40)]
    assert (past[0] > past[1]).all() and (past[1] > past[2]).all()


@pytest.mark.parametrize("stop", [1, 4])
def test_stopped_and_gone_on_with(stop):
    whole = live(20)
    p, h, s = live(20, stop)
    q, k, _ = code["begin"](N, N, 100.0, 0) + (None,)
    k.load(h.state())
    q.load(p.state())
    again = live(20, 6 - stop, (q, k, s))
    assert np.array_equal(whole[2], again[2]) and whole[1].n == again[1].n
