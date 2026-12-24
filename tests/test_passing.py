"""Down to the 1 km form and up again: no deer, sex, name, home or mother lost."""

import numpy as np
import pytest

from wights import Herd
from wights.coarse import Coarse, Rates
from wights.passing import Deer, bodies, child, down, mothers, up
from wights.standin import Square

ROOM, PAST = np.full((4, 4), 20.0), np.full((4, 4), 5.0)


@pytest.fixture(scope="module")
def herd():
    sq = Square(4000.0, 100.0, 3)
    h = Herd(sq.land, sq.standing(5), 3, 5)
    g = np.random.default_rng(0)
    sex = np.arange(60) % 3 // 2
    h.add(sex, g.integers(3, 8, 60) * 365 + 20, np.where(sex, 110, 74), 0.1, g.uniform(0, 4000, 60), g.uniform(0, 4000, 60))
    h.a["conceived"][h.a["sex"] == 0] = -80
    for _ in range(29):
        h.step(sq.food(h.month, h.standing))
    assert h.month % 12 == 10 and (h.a["mother"] >= 0).sum() > 5
    return h


def again(h):
    return Herd(h.land, h.standing, h.seed, h.month, h.s)


def test_nothing_lost(herd):
    new = again(herd)
    up(new, down(herd), bodies(herd, PAST, ROOM), PAST, ROOM)
    for k in ("ident", "sex", "dam"):
        assert (new.a[k] == herd.a[k]).all(), k
    assert np.allclose(new.a["hx"], herd.a["hx"], rtol=0, atol=1e-6) and np.allclose(new.a["hy"], herd.a["hy"], rtol=0, atol=1e-6)  # metres to km and back rounds
    assert (new.years.astype(int) == herd.years.astype(int)).all()
    who = lambda h, k: np.where(h.a[k] >= 0, h.a["ident"][h.a[k]], -1)  # noqa: E731
    assert (who(new, "mother") == who(herd, "mother")).all() and (who(new, "calf") == who(herd, "calf")).all()
    assert 0.9 < new.kg.sum() / herd.kg.sum() < 1.1
    sq = Square(4000.0, 100.0, 3)
    for _ in range(12):
        new.step(sq.food(new.month, new.standing))


def test_none_put_on_water(herd):
    wet = Square(4000.0, 100.0, 3).land
    wet.walkable = np.array(wet.walkable, bool)
    wet.walkable[:, 10:20] = False
    new = Herd(wet, herd.standing, herd.seed, herd.month, herd.s)
    d = down(herd)
    assert (~wet.walkable[(d.y * 10).astype(int), (d.x * 10).astype(int)]).any()
    up(new, d, bodies(herd, PAST, ROOM), PAST, ROOM)
    assert new.n == herd.n and wet.walkable.ravel()[new.a["cell"]].all()


def test_order_does_not_matter(herd):
    a, b, table = again(herd), again(herd), bodies(herd, PAST, ROOM)
    d = down(herd)
    turn = np.random.default_rng(1).permutation(herd.n)
    up(a, d, table, PAST, ROOM)
    up(b, Deer(*(q[turn] for q in d)), table, PAST, ROOM)
    assert a.digest() == b.digest()


def test_calves_of_the_1_km_form_find_their_mothers(herd):
    d = down(herd)
    r = Rates(np.tile([9.0, 0, 0], (10, 1)), np.tile([9.0, 0, 0], (5, 1)), np.zeros((1, 15)), 0.0, np.zeros((3, 2)), np.zeros((3, 1, 2)), 1.0, 4, np.full(4, 20.0))
    c = Coarse(d.sex, d.age, d.x, d.y, ROOM, r, who=d.who)
    c.step()
    e = Deer(*c.deer, np.full(c.n, -1))
    mum = mothers(e, 0)
    calves = np.flatnonzero(e.age == 0)
    assert len(calves) > 10 and (mum[calves] >= 0).all()
    assert np.allclose(e.x[calves], e.x[mum[calves]]) and (e.sex[mum[calves]] == 0).all()


def test_no_stag_no_hind_in_calf(herd):
    d = down(herd)
    d = Deer(*(q[d.sex == 0] for q in d))
    new = again(herd)
    up(new, d, bodies(herd, PAST, ROOM), PAST, ROOM)
    assert (new.a["conceived"] == -1).all() and (new.a["womb"] == 0).all()


def test_names_are_one_deers_only_within_a_place_and_between_two(herd):
    """One herd passed up as two places side by side, each with two springs of calves, beside the calves the 1 km form would name."""
    d, table, names = down(herd), bodies(herd, PAST, ROOM), []
    west = d.x < np.median(d.x)
    for side in (west, ~west):
        part, new, sq = Deer(*(v[side] for v in d)), again(herd), Square(4000.0, 100.0, 3)
        up(new, part, table, PAST, ROOM)
        names.append(part.who)
        for _ in range(20):
            before = new.next_id
            new.step(sq.food(new.month, new.standing))
            names.append(np.arange(before, new.next_id))
        assert len(np.unique(new.a["ident"])) == new.n
    names += [child(d.who, y) for y in range(20)]
    assert sum(map(len, names[1:21])) > 0 and sum(map(len, names[22:42])) > 0
    names = np.concatenate(names)
    assert len(np.unique(names)) == len(names)
