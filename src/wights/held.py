"""Herds kept down: hold() takes animals at random to a number, a stand-in for wolves and hunters; shoot() takes hinds and stags each to a number of their own, as stalkers do."""

import numpy as np

from .engine import DEAD, draw
from .herd import Herd, day_of


def _take(herd: Herd, go: np.ndarray) -> np.ndarray:
    gone = herd.a["ident"][go].copy()
    herd.book[DEAD] += sum(herd.a[k][go].sum() for k in ("lean", "fat", "womb"))
    herd.reorder(np.setdiff1d(np.arange(herd.n), go))
    return gone


def _lot(herd: Herd, k: int) -> np.ndarray:
    """A number in (0, 1) for each animal, keyed by animal and day, so the order of storage does not matter."""
    day = day_of(herd.month)
    return np.array([draw(herd.seed + 15485863, int(i), day, k) for i in herd.a["ident"]])


def _left(herd: Herd, per_km2: float) -> int:
    return round(per_km2 * herd.land.walkable.sum() * herd.ha / 100)


def hold(herd: Herd, per_km2: float) -> np.ndarray:
    """Take animals at random, each with the same chance, until per_km2 of the walkable land are left; call it once a year, in autumn.
    Returns the identities taken."""
    keep = _left(herd, per_km2)
    if herd.n <= keep:
        return np.empty(0, np.int64)
    return _take(herd, np.sort(np.argsort(_lot(herd, 0))[keep:]))


def shoot(herd: Herd, hinds: float | None = None, stags: float | None = None, prime: float = 3.0, calf_too: float = 1.0) -> np.ndarray:
    """Shoot hinds, or stags, of a year and over until so many per km2 of walkable land are left; None leaves that sex alone. It never adds.
    Call it for stags before October and for hinds before December, inside Scotland's seasons. A stag of five years or more is `prime` times as likely to be the next
    one taken as a younger one; hinds are taken whatever their age. A shot hind's calf of the year goes with her with chance calf_too, over and above the number.
    Returns the identities taken."""
    if prime <= 0 or not 0 <= calf_too <= 1:
        raise ValueError("prime must be over 0 and calf_too from 0 to 1")
    a, years, go = herd.a, herd.years, []
    wait = -np.log(_lot(herd, 1))
    for sex, per_km2 in ((0, hinds), (1, stags)):
        if per_km2 is None:
            continue
        of = np.flatnonzero((a["sex"] == sex) & (years >= 1))
        over = len(of) - _left(herd, per_km2)
        if over > 0:
            eager = np.where((sex == 1) & (years[of] >= 5), prime, 1.0)
            go.append(of[np.argsort(wait[of] / eager)[:over]])
            if sex == 0:
                calf = a["calf"][go[-1]]
                calf = calf[calf >= 0]
                go.append(calf[(years[calf] < 1) & (_lot(herd, 2)[calf] < calf_too)])
    go = np.unique(np.concatenate(go)) if go else np.empty(0, np.int64)
    return _take(herd, go) if len(go) else np.empty(0, np.int64)
