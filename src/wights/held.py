"""A herd held at a number: a stand-in for wolves and hunters, not a rule about either. Real ones choose by age, sex and place."""

import numpy as np

from .engine import DEAD, draw
from .herd import Herd, day_of


def hold(herd: Herd, per_km2: float) -> np.ndarray:
    """Take animals at random, each with the same chance, until per_km2 of the walkable land are left; call it once a year, in autumn.
    Returns the identities taken. Chance is keyed by animal and day, so the order of storage does not matter."""
    keep = round(per_km2 * herd.land.walkable.sum() * herd.ha / 100)
    if herd.n <= keep:
        return np.empty(0, np.int64)
    day = day_of(herd.month)
    lot = np.array([draw(herd.seed + 15485863, int(i), day, 0) for i in herd.a["ident"]])
    go = np.sort(np.argsort(lot)[keep:])
    gone = herd.a["ident"][go].copy()
    herd.book[DEAD] += sum(herd.a[k][go].sum() for k in ("lean", "fat", "womb"))
    herd.reorder(np.setdiff1d(np.arange(herd.n), go))
    return gone
