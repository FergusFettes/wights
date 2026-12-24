"""0.3 Deer beside a river 60 m wide for two years, cells of 100 and of 50 m: swims in a deer-year."""

import numpy as np

from wights import Herd
from wights.reluctance import WATER
from wights.standin import Square
from wights.start import founders

CHECK = dict(id="0.3", mark="within a tenth", data=[], licence="none needed", kind="open", expected="under a tenth", levels=["full"], minutes=1)


def swims(size, seed):
    n = round(2400 / size)
    sq = Square(2400.0, size, seed)
    sq.land.wet = np.zeros((n, n))
    sq.land.wet[:, n // 2] = 60.0
    sq.land.walkable[:, n // 2] = False
    sq.land.water = WATER
    h = Herd(sq.land, sq.standing(5), seed, 5)
    founders(h, 80, seed)
    deer = 0
    for _ in range(24):
        deer += h.n
        h.step(sq.food(h.month, h.standing))
    return sq.land.swims.sum() / (deer / 12)


def run(level, data):
    a, b = (np.mean([swims(size, s) for s in range(3)]) for size in (100.0, 50.0))
    return dict(value=float(abs(b / a - 1)), unit="of the swims at 100 m", passed=abs(b / a - 1) < 0.1, parts={"at_100": a, "at_50": b})
