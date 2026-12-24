"""0.1 Three years of deer on broken ground with a river: energy eaten against energy spent, kept and buried, and food grown against food eaten, rotted and standing."""

import numpy as np

from wights import Herd
from wights.reluctance import WATER
from wights.standin import Square
from wights.start import founders

CHECK = dict(id="0.1", mark="none, to the last joule and milligram", data=[], licence="none needed", kind="open", expected="0", levels=["full"], minutes=1)


def run(level, data):
    sq = Square(3000.0, 100.0, 1)
    sq.land.wet = np.zeros((30, 30))
    sq.land.wet[:, 15] = 60.0
    sq.land.walkable[:, 15] = False
    sq.land.water = WATER
    h = Herd(sq.land, sq.standing(5), 1, 5)
    founders(h, 300, 1)
    body, food = h.body_joules(), h.stock.sum(0)
    for _ in range(36):
        h.step(sq.food(h.month, h.standing))
    book = h.books()
    joules = abs(body + book.pop("eaten") - h.body_joules() - sum(book.values()))
    grown, lost, eaten = h.food_book
    mg = int(np.abs(food + grown - lost - eaten - h.stock.sum(0)).max())
    return dict(value=float(max(joules, mg)), unit="J or mg gone", passed=joules == 0 and mg == 0, parts={"joules": int(joules), "mg": mg, "deer": h.n})
