import numpy as np

from wights import Herd, hold
from wights.herd import Land
from wights.pasture import Pasture
from wights.start import founders


def herd(n=200, seed=1):
    land = Land(100.0, np.zeros((30, 30)), np.ones((30, 30), bool))
    p = Pasture(land, 0.4, 0.3, 0.3, seed=seed)
    h = Herd(land, p.standing(0), seed)
    founders(h, n, seed=seed)
    return p, h


def test_takes_down_to_the_number_and_never_adds():
    _, h = herd()
    gone = hold(h, 10)
    assert h.n == 90 and len(gone) == 110 and not np.isin(gone, h.a["ident"]).any()
    assert len(hold(h, 10)) == 0 and len(hold(h, 50)) == 0 and h.n == 90


def test_same_whatever_the_order_and_energy_is_booked():
    (_, a), (_, b) = herd(), herd()
    b.reorder(np.arange(b.n)[::-1])
    before = a.body_joules() + sum(a.books().values()) - a.books()["eaten"]
    hold(a, 5), hold(b, 5)
    assert a.digest() == b.digest()
    assert a.body_joules() + sum(a.books().values()) - a.books()["eaten"] == before


def test_takes_all_ages_and_sexes_alike():
    share = np.zeros(4)
    for seed in range(20):
        _, h = herd(seed=seed)
        kind = 2 * h.a["sex"] + (h.years >= 3)
        gone = np.isin(h.a["ident"], hold(Copy(h), 200 / 9 / 2))
        share += np.array([gone[kind == k].mean() for k in range(4)]) / 20
    assert np.abs(share - 0.5).max() < 0.05


class Copy(Herd):
    def __init__(self, h):
        self.__dict__ |= {**h.__dict__, "a": dict(h.a), "book": h.book.copy()}


def test_a_held_herd_lives_on():
    p, h = herd(60)
    for t in range(36):
        if t % 12 == 10:
            hold(h, 5)
            assert h.n <= 45
            assert (h.a["calf"] < h.n).all() and (h.a["mother"] < h.n).all()
        h.step(p.food(h.month, h.standing))
    assert h.n > 20
