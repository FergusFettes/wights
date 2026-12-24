"""Deer between the fine model and the 1 km form (docs/coarse-deer.md), in November. Down keeps every animal, its name, sex, age, home and mother; where it stood that day is not kept, and up puts it at home.
Up must make up its body: that of a deer of the fine model of its sex and age, with a calf or without as it is, on ground crowded and worn about alike."""

from typing import NamedTuple

import numpy as np

from .coarse import TYPICAL, around, wear
from .engine import _mix, built, draw
from .herd import day_of

BODY = 128  # what the draw is for
ALIKE = 30  # one body is drawn from so many of the nearest


class Deer(NamedTuple):
    who: np.ndarray
    sex: np.ndarray
    age: np.ndarray  # whole years
    x: np.ndarray  # km
    y: np.ndarray
    dam: np.ndarray  # -1 where not known


def down(herd):
    a = herd.a
    return Deer(a["ident"].copy(), a["sex"].copy(), herd.years.astype(int), a["hx"] / 1000, a["hy"] / 1000, a["dam"].copy())


def child(dam, year):
    """Name of the calf a hind has in a year of the 1 km form."""
    with np.errstate(over="ignore"):
        return (_mix(np.asarray(dam, np.uint64) * np.uint64(0x9E3779B97F4A7C15) + np.uint64(year + 1)) >> np.uint64(2)).astype(np.int64)


def told(deer, past, room):
    """How crowded and how worn the ground is round each deer, as logs."""
    v, u = (np.minimum(q.astype(int), k - 1) for q, k in zip((deer.y, deer.x), room.shape))
    heads = np.zeros(room.shape)
    np.add.at(heads, (v, u), 1)
    return np.log1p(TYPICAL * around(heads, 1) / np.maximum(around(room, 1), 1e-9))[v, u], np.log1p(wear(past, room))[v, u]


def mothers(deer, year):
    """Row of each calf's mother, -1 where she is dead or not known. `year`: of the 1 km form's last step, None if it has made none."""
    row = {int(w): i for i, w in enumerate(deer.who)}
    if year is not None:
        hinds = np.flatnonzero((deer.sex == 0) & (deer.age >= 2))
        born = {int(c): int(h) for c, h in zip(child(deer.who[hinds], year), hinds)}
    out = np.full(len(deer.who), -1)
    for i in np.flatnonzero(deer.age == 0):
        out[i] = row.get(int(deer.dam[i]), -1) if deer.dam[i] >= 0 else born.get(int(deer.who[i]), -1) if year is not None else -1
    return out


def bodies(herd, past, room):
    """What `up` draws from: one row a deer of a fine herd in November. Sex, days old, with calf, crowding, wear; lean, fat and frame against its size; days since it conceived or -1; womb."""
    a, d = herd.a, down(herd)
    size = np.array([built(herd.s, herd.seed, int(w)) for w in d.who])
    since = np.where(a["conceived"] >= 0, day_of(herd.month) - a["conceived"], -1)
    return np.column_stack([d.sex, day_of(herd.month) - a["born"], a["calf"] >= 0, *told(d, past, room), a["lean"] / size, a["fat"] / size, a["frame"] / size, since, a["womb"]])


def stand(land, x, y):
    """The cell of each home, or the nearest to it that can be walked."""
    ny, nx = land.shape
    v, u = np.minimum((y // land.size).astype(int), ny - 1), np.minimum((x // land.size).astype(int), nx - 1)
    dry = np.argwhere(land.walkable)
    for i in np.flatnonzero(~np.asarray(land.walkable, bool)[v, u]):
        v[i], u[i] = dry[np.argmin(np.hypot((dry[:, 0] + 0.5) * land.size - y[i], (dry[:, 1] + 0.5) * land.size - x[i]))]
    return v * nx + u


def up(herd, deer, table, past, room, year=None, sire=2):
    """Put the deer of the 1 km form into a fine herd in November, their names kept. sire: km within which a grown stag is found; with none no hind is in calf."""
    if herd.month % 12 != 10:
        raise ValueError("deer pass in November")
    n, n0, today = len(deer.who), herd.n, day_of(herd.month)
    crowd, worn = told(deer, past, room)
    mum = mothers(deer, year)
    calf = np.full(n, -1)
    calf[mum[mum >= 0]] = np.flatnonzero(mum >= 0)
    old = table[:, 1] // 365
    pick = np.empty(n, np.int64)
    for i in range(n):
        same = np.flatnonzero((table[:, 0] == deer.sex[i]) & ((old == deer.age[i]) | ((old >= 9) & (deer.age[i] >= 9))) & (table[:, 2] == (calf[i] >= 0)))
        if len(same) == 0:
            same = np.flatnonzero((table[:, 0] == deer.sex[i]) & ((old == deer.age[i]) | ((old >= 9) & (deer.age[i] >= 9))))
        t = table[same]
        off = (t[:, 3] - crowd[i]) ** 2 + (t[:, 4] - worn[i]) ** 2 + (0.2 * (t[:, 1] // 365 - deer.age[i])) ** 2
        near = same[np.argpartition(off, ALIKE)[:ALIKE]] if len(same) > ALIKE else same
        pick[i] = near[int(draw(herd.seed, int(deer.who[i]), herd.month, BODY) * len(near))]
    b = table[pick]
    size = np.array([built(herd.s, herd.seed, int(w)) for w in deer.who])
    grown = (deer.sex == 1) & (deer.age >= 3)
    near = np.array([(np.hypot(deer.x[grown] - x, deer.y[grown] - y) <= sire).any() for x, y in zip(deer.x, deer.y)])
    since = np.where(near & (deer.sex == 0), b[:, 8], -1)
    hx, hy = deer.x * 1000, deer.y * 1000
    new = dict(
        ident=deer.who, dam=np.where(mum >= 0, deer.who[mum], deer.dam), mother=np.where(mum >= 0, mum + n0, -1), group=0, sex=deer.sex, born=today - (deer.age * 365 + b[:, 1].astype(int) % 365),
        lean=b[:, 5] * size, fat=b[:, 6] * size, frame=np.maximum(b[:, 7], b[:, 5]) * size, conceived=np.where(since >= 0, today - since, -1), womb=np.where(since >= 0, b[:, 9], 0),
        calf=np.where(calf >= 0, calf + n0, -1), hx=hx, hy=hy, cell=stand(herd.land, hx, hy), alive=True,
    )  # fmt: skip
    herd.a = {k: np.concatenate([v, np.broadcast_to(np.asarray(new[k]).astype(v.dtype), n)]) for k, v in herd.a.items()}
    herd.next_id = max(herd.next_id, int(child(int(deer.who.min()), herd.month))) if n else herd.next_id  # names of calves to come, clear of every other place's
