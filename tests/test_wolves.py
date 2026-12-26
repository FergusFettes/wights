import numpy as np

from wights import RED_DEER, Herd
from wights.standin import Square
from wights.start import founders
from wights.wolves import APPETITE, FEW, MANY, Ways, Wolves


def world(deer=2000, seed=0, **more):
    sq = Square(side=20000.0, size=250.0, seed=seed)
    h = Herd(sq.land, sq.standing(0), seed, species=RED_DEER)
    founders(h, deer, seed)
    return sq, h, Wolves(h, seed, **more)


def test_kills_are_gone_once_and_only_from_packs_grounds():
    _, h, w = world()
    n = h.n
    killed = w.month()
    assert killed > 0 and h.n == n - killed == n - sum(w.took.values())


def test_meat_taken_is_meat_wanted():
    """A steady pack on plentiful deer eats its wants, month after month."""
    ways = Ways(lives=1.0, litter=0.0, half=0.0, leaves=0.0)
    _, h, w = world(8000, ways=ways)
    for p in w.packs:
        p.young = 0
    before = h.kg.sum()
    for _ in range(3):  # the herd stands still, January three times
        w.month()
    want = w.n * 31 * 3 * ways.eats / ways.edible
    assert 0 <= before - h.kg.sum() - want < 250 * len(w.packs)


def test_few_deer_starve_wolves_and_no_deer_ends_them_on_an_island():
    _, h, w = world(8000, closed=True)
    w.month()
    fat = w.fed
    h.reorder(np.arange(40))
    w.month()
    assert w.fed < 0.5 * fat
    h.reorder(np.empty(0, int))
    for t in range(240):
        h.month = t
        w.month()
    assert w.n == 0


def test_calves_and_the_old_go_first():
    _, h, w = world(6000)
    young, old = (h.years < 1).mean(), (h.years >= 10).mean()
    for _ in range(6):
        w.month()
    took = w.took["old"] / sum(w.took.values())
    assert took > 1.8 * old and young == 0


def test_the_two_ends_stand_either_side():
    taken = []
    for ends in (FEW, {}, MANY):
        _, h, w = world(6000, ways=Ways(**ends))
        taken.append(sum(w.month() for _ in range(6)))
    assert taken[0] < taken[1] < taken[2]


def test_packs_keep_to_a_size_when_deer_are_plenty():
    """Told, not set: grown wolves and young in early winter; western Poland had 2 to 9, mean 4.8 in 2012."""
    _, h, w = world(8000)
    keep = h.state()
    sizes = []
    for t in range(12 * 30):
        h.load(keep)
        h.month = t
        w.month()
        if t % 12 == 11 and t > 60:
            sizes += [p.n for p in w.packs]
    assert 3.5 < np.mean(sizes) < 7


def test_the_same_seed_the_same_wolves():
    a, b = (world(3000, seed=4) for _ in range(2))
    for x in (a, b):
        for _ in range(5):
            x[2].month()
            x[1].step(x[0].food(x[1].month, x[1].standing))
    assert a[1].digest() == b[1].digest() and a[2].n == b[2].n


def test_a_pack_that_kills_all_it_can_reach_and_wants_more_is_not_fed():
    _, h, w = world(8000, ways=Ways(half=1e-9))  # finds all it wants, while there is a deer
    h.reorder(np.arange(3))
    meat = h.kg.sum() * w.ways.edible
    want = w.n * 31 * w.ways.eats
    w.month()
    assert h.n == 0 and w.fed <= 2 * meat / want


def test_nearly_grown_pups_want_as_much_in_january_as_in_december():
    got = []
    for m in (11, 0, 2):
        _, h, w = world(8000, ways=Ways(half=1e-9))
        for p in w.packs:
            p.pups = 4
        h.month, kg = m, h.kg.sum()
        w.month()
        got.append(kg - h.kg.sum())
    assert max(got) - min(got) < 0.1 * got[0]


def test_by_appetite_wolves_take_what_they_need_until_deer_are_few():
    got = {}
    for deer in (8000, 4000, 400):  # 20, 10 and 1 a km2
        _, h, w = world(deer, ways=Ways(**APPETITE["least"]))
        w.month()
        got[deer] = w.fed
    assert got[8000] > 0.97 and got[4000] > 0.97 and got[400] < 0.9


def test_what_others_take_is_killed_for():
    kg = []
    for lost in (0.0, 0.5):
        _, h, w = world(8000, ways=Ways(plenty=3.0, lost=lost))
        had = h.kg.sum()
        w.month()
        kg.append(had - h.kg.sum())
    assert 1.6 < kg[1] / kg[0] < 2.4
