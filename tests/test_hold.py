import numpy as np

from wights import Herd, hold, shoot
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


def kinds(h):
    return h.a["sex"], h.years >= 1


def test_shoots_each_sex_to_its_own_number():
    _, h = herd()
    stags = ((h.a["sex"] == 1) & (h.years >= 1)).sum()
    shoot(h, hinds=4)
    sex, old = kinds(h)
    assert (old & (sex == 0)).sum() == 36 and (old & (sex == 1)).sum() == stags
    shoot(h, stags=3)
    sex, old = kinds(h)
    assert (old & (sex == 0)).sum() == 36 and (old & (sex == 1)).sum() == 27
    assert len(shoot(h, 4, 3)) == 0 and len(shoot(h)) == 0


def grown():
    p, h = herd(60)
    while h.month < 23:
        h.step(p.food(h.month, h.standing))
    return h


def test_calves_go_with_their_mothers_or_stay():
    h = grown()
    calf_of = dict(zip(h.a["ident"], np.where(h.a["calf"] >= 0, h.a["ident"][h.a["calf"]], -1)))
    young = set(h.a["ident"][h.years < 1])
    a, b = Copy(h), Copy(h)
    with_, without = shoot(a, hinds=1), shoot(b, hinds=1, calf_too=0)
    theirs = {calf_of[i] for i in without} & young
    assert theirs and set(with_) == set(without) | theirs and not theirs & set(without)
    assert (a.a["calf"] < a.n).all() and (a.a["mother"] < a.n).all()


def test_shooting_keeps_the_books_and_does_not_mind_the_order():
    h = grown()
    a, b = Copy(h), Copy(h)
    b.reorder(np.arange(b.n)[::-1])
    before = a.body_joules() + sum(a.books().values()) - a.books()["eaten"]
    shoot(a, 1, 1), shoot(b, 1, 1)
    assert a.digest() == b.digest()
    assert a.body_joules() + sum(a.books().values()) - a.books()["eaten"] == before


def test_grown_stags_are_sought_out_and_hinds_are_not():
    share = np.zeros((2, 2, 2))
    for seed in range(20):
        _, h = herd(seed=seed)
        for k, prime in enumerate((1.0, 6.0)):
            c = Copy(h)
            gone = np.isin(h.a["ident"], shoot(c, 6, 5, prime))
            for sex in (0, 1):
                for old in (0, 1):
                    share[k, sex, old] += gone[(h.a["sex"] == sex) & ((h.years >= 5) == old)].mean() / 20
    assert abs(share[0, 1, 1] - share[0, 1, 0]) < 0.08 and share[1, 1, 1] > share[1, 1, 0] + 0.25
    assert np.array_equal(share[0, 0], share[1, 0]) and abs(share[0, 0, 0] - share[0, 0, 1]) < 0.08
