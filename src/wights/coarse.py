"""Deer by the year on 1 km ground: every deer a row with its age, sex and home, crowding told by the square kilometre (docs/coarse-deer.md).
Rates come from the fine model through scripts/coarse_fit.py. The year runs from November to November."""

from math import erf
from typing import NamedTuple

import numpy as np
from numba import njit, prange

from .engine import _mix, draw

CLASS = ("calf", "yearling", "two", "grown", "old")  # in each sex: under 1, 1, 2, 3 to 8, 9 and more
TYPICAL = 20.0  # crowding is told as deer per km2 of ground with room for so many
FILL = 0.1  # share of its room, held of late years, at which a cell is worth half as much
SLOW = 10.0  # years or so that ground remembers its deer
WIDE = 3  # cells round a deer whose past crowding tells on it: wear
COST = 10.0  # deer per km2 of room, fresh, that must be found before staying pays for the walk
PARTS = 64  # the deer are worked in so many parts, on as many cores as there are
LIVE, CALVE, SEX, SHIFT, LOOK = 1, 2, 3, 4, 16  # what a draw is for


class Rates(NamedTuple):
    live: np.ndarray  # 10 x 3, hinds then stags: log odds of living the year, at no crowding, for each log(1 + crowding) and for each log(1 + wear)
    calve: np.ndarray  # 5 x 3: of a hind having a calf alive next November
    years: np.ndarray  # years x 15: how each year shifted `live` and `calve`; whole years are drawn, so classes suffer together
    blur: float  # spread added to a drawn year, so that a year may be worse than any seen
    pull: np.ndarray  # 3 x 2, calves, hinds, stags: km a year a home shifts for each unit of `pulls`, next door and by trips
    wander: np.ndarray  # 3 x many x 2: km, what is left of a year's shift, as seen
    leave: float  # km, mean distance of a young stag's first look
    looks: int  # places looked at
    room: np.ndarray  # deer per km2 that each ground came to hold: grassland, heath, wet, wood


@njit(cache=True, parallel=True)
def pulls(past, room, reach):
    """What pulls a home from each cell, east and north: ground next to it, and better ground that a trip of 2 km or more would find, where a hind lingers.
    Worth of a cell: its room, less as it has been grazed of late years (`past`). Trips fall with distance as in the fine model (r^-1.6 beyond r), and a day spent far off pulls by the distance."""
    ny, nx = past.shape
    worth = np.zeros((ny, nx))
    for v in range(ny):
        for u in range(nx):
            if room[v, u] > 0:
                worth[v, u] = room[v, u] / (1 + past[v, u] / room[v, u] / FILL)
    spots = [(b, a) for b in range(-reach, reach + 1) for a in range(-reach, reach + 1) if 0 < np.hypot(a, b) <= reach]
    m = len(spots)
    by, ax, close, trip = np.empty(m, np.int64), np.empty(m, np.int64), np.empty(m), np.zeros(m)
    for i, (b, a) in enumerate(spots):
        far = np.hypot(a, b)
        by[i], ax[i], close[i] = b, a, far**-5.0
        if far >= 2:
            trip[i] = far**-3.6
    out = np.zeros((ny, nx, 2, 2))
    for v in prange(ny):
        for u in range(nx):
            if past[v, u] == 0:
                continue
            here = worth[v, u]
            e0 = n0 = e1 = n1 = 0.0
            for i in range(m):
                p, q = v + by[i], u + ax[i]
                if p < 0 or q < 0 or p >= ny or q >= nx:
                    continue
                w = worth[p, q]
                part = 1 / (w + here + COST)
                near = close[i] * w * part
                e0 += near * ax[i]
                n0 += near * by[i]
                if w > here:
                    far = trip[i] * (w - here) * part
                    e1 += far * ax[i]
                    n1 += far * by[i]
            out[v, u, 0, 0], out[v, u, 0, 1], out[v, u, 1, 0], out[v, u, 1, 1] = e0, e1, n0, n1
    return out


@njit(cache=True)
def around(a, k):
    """Sum of `a` over the cells within k each way, the map's edge allowed for."""
    ny, nx = a.shape
    s = np.zeros((ny + 1, nx + 1))
    for v in range(ny):
        row = 0.0
        for u in range(nx):
            row += a[v, u]
            s[v + 1, u + 1] = s[v, u + 1] + row
    out = np.empty((ny, nx))
    for v in range(ny):
        for u in range(nx):
            v0, v1, u0, u1 = max(0, v - k), min(ny, v + k + 1), max(0, u - k), min(nx, u + k + 1)
            out[v, u] = s[v1, u1] - s[v0, u1] - s[v1, u0] + s[v0, u0]
    return out


@njit(cache=True)
def crowding(heads, room):
    """This year's crowding in each cell and the eight round it. No deer press in from sea or from beyond the map, so such cells count as empty ground, five of the nine at most: more was never seen in the fine model."""
    d, area, land = around(heads, 1), around(room, 1), around(np.where(room > 0, 1.0, 0.0), 1)
    return np.where(area > 0, TYPICAL * d / np.maximum(area, 1e-9) * np.maximum(land, 4.0) / 9, 0.0)


@njit(cache=True)
def wear(past, room):
    """Crowding of late years in the country round each cell: ground long grazed feeds deer worse than ground lately filled."""
    d, area = around(past, WIDE), around(room, WIDE)
    return np.where(area > 0, TYPICAL * d / np.maximum(area, 1e-9), 0.0)


@njit(cache=True, parallel=True)
def step(who, sex, age, x, y, room, past, seed, year, live, calve, years, row, more, pull, wander, leave, looks, mate, drift, reach):
    ny, nx = room.shape
    n = len(who)
    heads, stags = np.zeros((ny, nx)), np.zeros((ny, nx), np.bool_)
    for i in range(n):
        v, u = int(y[i]), int(x[i])
        heads[v, u] += 1
        stags[v, u] |= sex[i] == 1 and age[i] >= 3
    crowd, sire, flow = np.log1p(crowding(heads, room)), np.zeros((ny, nx), np.bool_), pulls(past, room, reach)
    for v in range(ny):
        for u in range(nx):
            if heads[v, u] == 0:
                continue
            sire[v, u] = stags[max(0, v - mate) : v + mate + 1, max(0, u - mate) : u + mate + 1].any()
    tired = np.log1p(wear(past, room))
    # Each part writes to its own stretch, wide enough for all its deer and a calf a hind; then they are closed up in order.
    cut = np.array([n * p // PARTS for p in range(PARTS + 1)])
    first, last = np.zeros(PARTS + 1, np.int64), np.zeros(PARTS, np.int64)
    for p in range(PARTS):
        first[p + 1] = first[p] + cut[p + 1] - cut[p] + (sex[cut[p] : cut[p + 1]] == 0).sum()
    grown = first[PARTS]
    who2, sex2, age2, x2, y2 = np.empty(grown, np.int64), np.empty(grown, np.int8), np.empty(grown, np.int16), np.empty(grown), np.empty(grown)
    for part in prange(PARTS):
        out = first[part]
        for i in range(cut[part], cut[part + 1]):
            v, u, me = int(y[i]), int(x[i]), who[i]
            shift, blur = years[row[v, u]], more[v, u]
            k = min(age[i], 3) if age[i] < 9 else 4
            c = sex[i] * 5 + k
            lives = draw(seed, me, year, LIVE) < 1 / (1 + np.exp(-(live[c, 0] + live[c, 1] * crowd[v, u] + live[c, 2] * tired[v, u] + shift[c] + blur)))
            calf = sex[i] == 0 and k > 0 and sire[v, u] and draw(seed, me, year, CALVE) < 1 / (1 + np.exp(-(calve[k, 0] + calve[k, 1] * crowd[v, u] + calve[k, 2] * tired[v, u] + shift[10 + k] + blur)))
            if not (lives or calf):
                continue
            tx, ty = x[i], y[i]
            if sex[i] == 1 and age[i] == 1:
                best = 1e30
                for q in range(looks):
                    far = -leave * np.log(draw(seed, me, year, LOOK + 2 * q))
                    turn = 2 * np.pi * draw(seed, me, year, LOOK + 1 + 2 * q)
                    a, b = x[i] + far * np.cos(turn), y[i] + far * np.sin(turn)
                    if 0 <= a < nx and 0 <= b < ny and room[int(b), int(a)] > 0:
                        full = (1 + heads[int(b), int(a)]) / room[int(b), int(a)]
                        if full < best:
                            best, tx, ty = full, a, b
            else:
                g = 0 if age[i] == 0 else 1 + sex[i]
                w = wander[g, int(draw(seed, me, year, SHIFT) * wander.shape[1])]
                a = x[i] + drift * (pull[g] * flow[v, u, 0]).sum() + w[0]
                b = y[i] + drift * (pull[g] * flow[v, u, 1]).sum() + w[1]
                if 0 <= a < nx and 0 <= b < ny and room[int(b), int(a)] > 0:
                    tx, ty = a, b
            if lives:
                who2[out], sex2[out], age2[out], x2[out], y2[out] = me, sex[i], age[i] + 1, tx, ty
                out += 1
            if calf:
                who2[out] = np.int64(_mix(np.uint64(me) * np.uint64(0x9E3779B97F4A7C15) + np.uint64(year + 1)) >> np.uint64(2))
                sex2[out], age2[out], x2[out], y2[out] = draw(seed, me, year, SEX) >= 0.5, 0, tx, ty
                out += 1
        last[part] = out
    end = last[0]
    for p in range(1, PARTS):
        m = last[p] - first[p]
        for k in range(m):
            who2[end + k], sex2[end + k], age2[end + k], x2[end + k], y2[end + k] = who2[first[p] + k], sex2[first[p] + k], age2[first[p] + k], x2[first[p] + k], y2[first[p] + k]
        end += m
    return who2[:end], sex2[:end], age2[:end], x2[:end], y2[:end]


@njit(cache=True)
def rank(z, n):
    """Place among n, from 0, of a normal chance."""
    out = np.empty(z.shape, np.int64)
    for i, v in np.ndenumerate(z):
        out[i] = min(int(0.5 * (1 + erf(v / 2**0.5)) * n), n - 1)
    return out


def spread(a, shape):
    """A map of blocks drawn out to `shape` cells, straight lines between the blocks' middles."""
    for ax, n in enumerate(shape):
        at = np.clip((np.arange(n) + 0.5) * a.shape[ax] / n - 0.5, 0, a.shape[ax] - 1)
        k = np.minimum(at.astype(int), max(a.shape[ax] - 2, 0))
        w = np.expand_dims(at - k, 1 - ax)
        a = np.take(a, k, ax) * (1 - w) + np.take(a, np.minimum(k + 1, a.shape[ax] - 1), ax) * w
    return a


class Sharing:
    """How places share a year's luck. seen: recorded years x blocks north to south x blocks west to east, each place's years about 0.
    A made year is a chance mix of the recorded ones, so that any two places go together as they did in the record."""

    def __init__(self, seen, shape):
        self.seen, self.shape = np.asarray(seen, float), shape
        self.sd = np.sqrt(sum(spread(a, shape) ** 2 for a in self.seen))

    def year(self, seed, year, use):
        """Normal chances over the map, spread 1 at every place."""
        n, me = len(self.seen), 0x3FFFFFFFFFFFFFFE - use
        g = np.array([np.sqrt(-2 * np.log(draw(seed, me, year, 2 * t))) * np.cos(2 * np.pi * draw(seed, me, year, 2 * t + 1)) for t in range(n)])
        return spread(np.tensordot(g, self.seen, 1), self.shape) / self.sd


class Coarse:
    """x, y: homes in km from the map's first corner. room: deer each cell has room for, its ground times `Rates.room`, 0 on water.
    sharing: how places share a year's luck, a Sharing; none: one year for the whole map.
    drift: how readily homes shift, 1 as in the fine model. mate: cells within which a stag is found. reach: cells within which a trip counts."""

    def __init__(self, sex, age, x, y, room, rates, seed=0, year=0, mate=2, drift=1.0, reach=11, who=None, past=None, sharing=None):
        n = len(sex)
        self.deer = (np.arange(n) if who is None else np.asarray(who, np.int64), np.asarray(sex, np.int8), np.asarray(age, np.int16), np.asarray(x, float), np.asarray(y, float))
        self.room, self.r, self.seed, self.year, self.mate, self.drift, self.reach = np.asarray(room, float), rates, seed, year, mate, drift, reach
        self.past = np.zeros(self.room.shape) if past is None else np.array(past, float)  # deer in each cell of late years; none: ground no deer has grazed
        self.sharing = sharing
        c = rates.years - rates.years.mean(0)
        v = np.linalg.svd(c, full_matrices=False)[2][0]
        self.worst_first = np.argsort(c @ (v * np.sign(v.sum())), kind="stable")  # years by how all classes fare together

    @property
    def n(self):
        return len(self.deer[0])

    def luck(self):
        """Which of the fine model's years each cell has, and what is added to its chances. Where years are shared by place, a cell's chance picks its year from the worst up."""
        t, me, ny, nx = self.r.years, 0x3FFFFFFFFFFFFFFF, *self.room.shape
        if self.sharing is None:
            k = int(draw(self.seed, me, self.year, 0) * len(t))
            blur = self.r.blur * np.sqrt(-2 * np.log(draw(self.seed, me, self.year, 1))) * np.cos(2 * np.pi * draw(self.seed, me, self.year, 2))
            return np.full((ny, nx), k), np.full((ny, nx), blur)
        return self.worst_first[rank(self.sharing.year(self.seed, self.year, 0), len(t))], self.r.blur * self.sharing.year(self.seed, self.year, 1)

    def step(self):
        r, (ny, nx) = self.r, self.room.shape
        heads = np.bincount(self.deer[4].astype(np.int64) * nx + self.deer[3].astype(np.int64), minlength=ny * nx).reshape(ny, nx)
        self.past += (heads - self.past) / SLOW
        if self.n:
            self.deer = step(*self.deer, self.room, self.past, self.seed, self.year, r.live, r.calve, r.years, *self.luck(), r.pull, r.wander, r.leave, r.looks, self.mate, self.drift, self.reach)
        self.year += 1


def save(path, rates):
    np.savez_compressed(path, **rates._asdict())


def load(path):
    z = np.load(path)
    return Rates(**{k: z[k] if z[k].ndim else z[k].item() for k in Rates._fields})
