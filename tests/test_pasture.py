import numpy as np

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
