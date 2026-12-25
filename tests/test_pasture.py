import numpy as np
import pytest

from wights import Herd
from wights.herd import Land
from wights.pasture import Pasture
from wights.standin import Square, Supply


def same_ground():
    s = Square(side=2000.0, seed=3, supply=Supply(chill=0.0))
    s.cover[s.cover[..., 3] == 1] = [0.25, 0.25, 0.25, 0.25]
    wood = s.cover[..., 3]
    bare = s.cover[..., :3] / (1 - wood)[..., None]
    p = Pasture(Land(100.0, np.zeros(wood.shape), np.ones(wood.shape, bool)), *np.moveaxis(bare, -1, 0), seed=3)
    p.lay(wood)
    return s, p


def test_it_is_the_made_up_square_on_the_same_ground():
    s, p = same_ground()
    q = p.p
    yearly = np.array([[q.grassland, 0, 0, 0], [q.heath[0], 0, q.heath[1], 0], [q.wet[0], 0, q.wet[1], 0], [q.wood[0], 0, 0, q.wood[1]]])
    s.yearly = s.cover @ yearly
    s.wet = s.cover[..., 2] * q.wet[0] / s.yearly[..., 0]
    s._ungrazed()
    for m in range(14):
        a, b = s.food(m, s.standing(m)), p.food(m, p.standing(m))
        for x, y in ((v, vars(b)[k]) for k, v in vars(a).items() if k != "twig"):
            assert np.allclose(x, y) if not isinstance(x, tuple) else x == y


def test_laying_new_trees_keeps_the_age_of_the_grass_and_takes_the_browse_given():
    _, p = same_ground()
    p.food(5, p.standing(5))
    age = p.age.copy()
    browse = np.full(p.land.shape, 42.0)
    p.lay(np.full(p.land.shape, 0.5), browse)
    assert (p.age == age).all() and (p.yearly[..., 3] == 42).all()


def test_heather_as_measured_stands_through_winter():
    from wights.standin import Supply

    land = Land(100.0, np.zeros((3, 3)), np.ones((3, 3), bool))
    few, many = (Pasture(land, 0.0, 1.0, 0.0, supply=Supply(stand=v)) for v in (0.0, 1.0))
    assert 3000 < many.standing(2)[..., 2].mean() < 5000 and many.standing(2)[..., 2].mean() > 2 * few.standing(2)[..., 2].mean()
    assert many.standing(2)[..., 2].mean() > 0.8 * many.standing(8)[..., 2].mean()
    np.testing.assert_array_equal(few.standing(2)[..., :2], many.standing(2)[..., :2])


def test_food_in_patches_is_bitten_at_its_own_thickness():
    from wights.standin import Supply, spread

    assert spread([300.0, 0.0], [0.3, 0.7]) == pytest.approx(0.3)
    assert spread([300.0, 700.0], [0.3, 0.7]) == pytest.approx(1.0)
    land = Land(100.0, np.zeros((3, 3)), np.ones((3, 3), bool))
    ate = []
    for ground, thick in (((0.0, 1.0, 0.0), 0.0), ((0.0, 1.0, 0.0), 1.0), ((0.1, 0.0, 0.0), 0.0), ((0.1, 0.0, 0.0), 1.0)):
        p = Pasture(land, *ground, supply=Supply(thick=thick))
        h = Herd(land, p.standing(8), 1, 8)
        h.add([0] * 5, 5 * 365, 70, 0.1, np.linspace(20, 280, 5), np.linspace(20, 280, 5))
        ate.append(h.step(p.food(8, h.standing)).eaten.sum())
    assert ate[0] == ate[1]
    assert ate[3] > 1.3 * ate[2]


def test_the_floor_under_trees_is_nearly_bare_in_january():
    land = Land(100.0, np.zeros((2, 2)), np.ones((2, 2), bool))
    stood = []
    for crowns, bare in ((1.0, 0.0), (1.0, 1.0), (0.0, 0.0), (0.0, 1.0)):
        p = Pasture(land, 1.0, 0.0, 0.0, supply=Supply(bare=bare, wood=(800.0, 200.0)))
        p.lay(np.full((2, 2), crowns))
        stood.append(p.standing(0)[0, 0, :2])
    assert stood[0][0] > 150 and 15 < stood[1][0] < 100 and stood[1][1] < 50
    assert (stood[2] == stood[3]).all()


@pytest.mark.parametrize("crowns", [0.95, 0.8, 0.5])
def test_open_ground_does_not_pay_for_the_floor_beside_it(crowns):
    def stood(c, m):
        p = Pasture(Land(100.0, np.zeros((2, 2)), np.ones((2, 2), bool)), 1.0, 0.0, 0.0, supply=Supply(bare=1.0, wood=(800.0, 200.0)))
        p.lay(np.full((2, 2), c))
        return p.standing(m)[0, 0, :2]

    for m in range(12):
        assert stood(crowns, m) == pytest.approx(crowns * stood(1.0, m) + (1 - crowns) * stood(0.0, m), rel=1e-3)
