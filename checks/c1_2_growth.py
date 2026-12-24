"""1.2 Yearly growth of hinds over a year old, 60 deer put on 25 km2, years 3 to 10, stand-in's ground, working body. Four herds of other luck, their middle."""

import numpy as np

from wights import RED_DEER, Herd
from wights.standin import Square
from wights.start import founders

CHECK = dict(id="1.2", mark="between Rum's 0.144 and the 0.38 of the fastest study", data=[], licence="Clutton-Brock and others 1985; Forsyth and others 2010, table 1", kind="spent", expected="0.12 to 0.18", levels=["full"], minutes=1)


def grows(seed):
    sq = Square(5000.0, 100.0, seed)
    h = Herd(sq.land, sq.standing(5), seed, 5, RED_DEER._replace(breed=1.0, build=0.08, womb_size=0.75))
    founders(h, 60, seed)
    n = []
    for _ in range(11):
        n.append(((h.a["sex"] == 0) & (h.years >= 1)).sum())
        for _ in range(12):
            h.step(sq.food(h.month, h.standing))
    return np.log(max(n[10], 1) / max(n[3], 1)) / 7


def run(level, data):
    v = [grows(s) for s in range(4)]
    mid = float(np.median(v))
    return dict(value=mid, unit="a year, log", better="higher", passed=0.144 <= mid <= 0.38, parts={"low": min(v), "high": max(v)}, note="seven studies elsewhere 0.19 to 0.38, mean 0.30")
