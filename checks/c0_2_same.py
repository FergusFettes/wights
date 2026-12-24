"""0.2 The same herd as it is, stored in another order each month, and stopped, saved and gone on with."""

import numpy as np

from wights import Herd
from wights.standin import Square
from wights.start import founders

CHECK = dict(id="0.2", mark="alike to the bit", data=[], licence="none needed", kind="open", expected="0 of 2 differ", levels=["full"], minutes=1)


def fresh():
    sq = Square(3000.0, 100.0, 2)
    h = Herd(sq.land, sq.standing(5), 2, 5)
    founders(h, 200, 2)
    return sq, h


def live(sq, h, months):
    for _ in range(months):
        h.step(sq.food(h.month, h.standing))


def run(level, data):
    sq, h = fresh()
    live(sq, h, 30)
    whole = h.digest()
    sq, h = fresh()
    rng = np.random.default_rng(0)
    for _ in range(30):
        h.reorder(rng.permutation(h.n))
        live(sq, h, 1)
    mixed = h.digest()
    sq, h = fresh()
    live(sq, h, 11)
    saved, ground = {k: np.array(v) for k, v in h.state().items()}, sq.state()
    sq = Square(3000.0, 100.0, 2)
    h = Herd(sq.land, sq.standing(5), 2)
    h.load(saved)
    sq.load(ground)
    live(sq, h, 19)
    odd = (mixed != whole) + (h.digest() != whole)
    return dict(value=float(odd), unit="of 2 differ", passed=odd == 0)
