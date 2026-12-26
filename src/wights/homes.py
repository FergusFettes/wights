"""Two homes a deer: one for November to April, one for May to October (docs/predictions.md 137). Off unless a run calls it before each month, as Wolves.
Each home drifts to where its deer feeds as the one home always did, but in its own half of the year alone, so each answers to that half's food, snow and shelter."""

import numpy as np

APART = {"low": 1300.0, "high": 7000.0}  # m between the two at most: a quarter and a half of 79 Norwegian hinds with winter and summer middles nearer than this
AUTUMN, SPRING = 10, 4  # November, May


class TwoHomes:
    def __init__(self, apart):
        self.apart, self.other = apart, {}  # the home not in use, by who

    def month(self, h):
        """Before the deer live the month: at the turn of the half-year each takes up its other home."""
        if h.month % 12 not in (AUTUMN, SPRING) or not h.n:
            return
        a, was = h.a, self.other
        young, now = h.years < 2, {}
        for i, (who, dam, x, y) in enumerate(zip(a["ident"].tolist(), a["dam"].tolist(), a["hx"].tolist(), a["hy"].tolist(), strict=True)):
            to = was.get(who) or (was.get(dam) if young[i] else None) or (x, y)  # the young learn their mother's
            far = np.hypot(to[0] - x, to[1] - y)
            if far > self.apart:
                to = (x + (to[0] - x) * self.apart / far, y + (to[1] - y) * self.apart / far)
            now[who] = (x, y)
            a["hx"][i], a["hy"][i] = to
        self.other = now
