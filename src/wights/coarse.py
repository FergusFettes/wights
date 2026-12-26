"""Deer by the year on 1 km ground: every deer a row with its age, sex and home, crowding told by the square kilometre (docs/coarse-deer.md).
Rates come from the fine model through scripts/coarse_fit.py. The year runs from November to November."""

from math import erf
from typing import NamedTuple

import numpy as np
from numba import njit, prange

from .engine import _mix, _willing, draw
from .reluctance import WATER

_COMPILED_WITH = "93b8787d6ea2"  # scripts/compiled_with.py

CLASS = ("calf", "yearling", "two", "grown", "old")  # in each sex: under 1, 1, 2, 3 to 8, 9 and more
TYPICAL = 20.0  # crowding is told as deer per km2 of ground with room for so many
FILL = 0.1  # share of its room, held of late years, at which a cell is worth half as much
SLOW = 10.0  # years or so that ground remembers its deer
WIDE = 3  # cells round a deer whose past crowding tells on it: wear
COST = 10.0  # deer per km2 of room, fresh, that must be found before staying pays for the walk
FINE = 10  # cells of the shore map to a km
FROM, BEYOND = 2.0, (0.46, 0.46, 0.40)  # km: shifts of homes longer than the first fall away evenly, by these means for calves, hinds and stags, in 3.1 million deer-years of the fine model; so none is too long to happen
PARTS = 64  # the deer are worked in so many parts, on as many cores as there are
LIVE, CALVE, SEX, SHIFT, SWIM, SINK, TAIL, GO, HOW_FAR, ROAD, LOOK, RING = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 16, 64  # what a draw is for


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

AGEING, AT = 0.24, (13.0, 12.4)  # log odds of living the year lost by each year of age past nine, and the mean age of those deer, hinds and stags: 440,000 deer-years of the runs the rates come from

TOP = np.log(np.array([0.01, 0.44, 0.60, 0.66, 0.62]) / (1 - np.array([0.01, 0.44, 0.60, 0.66, 0.62])))  # calves alive in November a hind, by class, below 10 deer per km2 in those same runs: the fitted lines run past it on fresh ground


class Leaving(NamedTuple):
    """Deer that leave their birthplace for good, once, in their third summer. Shares and stags' lengths: 468 marked deer of Snillfjord, Norway (Loe and others 2009, doi 10.1098/rspb.2009.0224),
    a hunted herd that never filled. Hinds' length is taken as the stags', the deaths are a guess (docs/predictions.md 62)."""

    hinds: float = 0.10  # share that leave
    stags: float = 1.80  # log odds that a stag leaves, at density 0 of theirs
    fall: float = -2.80  # and for each unit of it: 0.1 stands for empty ground, 0.9 for full
    near: float = 8.7  # km, the least that counts as leaving
    beyond: tuple = (17.3, 28.3)  # km past that, on the mean, from empty and from full ground; it falls away evenly and has no end
    hinds_far: float = 1.0  # a hind's length past `near` over a stag's: none is printed; 0.06 is only just past
    full: float = 20.0  # crowding that counts as full
    dies: float = 0.05  # of leaving
    bearings: float = 4.0  # ways thought of, the roomiest taken; 1 is chance. Marked deer settled where there were a fifth fewer than chance gives
    round: float = 0.0  # 1: who leaves past the north or south edge comes in at the other, as on the fine model's strip

    def flat(self):
        return (self.hinds, self.stags, self.fall, self.near, *self.beyond, self.full, self.dies, self.round, self.bearings, self.hinds_far)


LEAVING = {"low": Leaving(hinds=0.02, beyond=(8.7, 14.2), dies=0.2), "working": Leaving(), "high": Leaving(hinds=0.20, dies=0.0)}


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


@njit(cache=True)
def water(dry, x0, y0, x1, y1, round_m):
    """Width, m, of the widest water on the straight way between two homes, km, on the shore map `dry`; 0 if there is none or if a way round on land,
    kept within half of `round_m` of the water's middle, is no longer than `round_m`. -1 if the way ends in water."""
    ny, nx = dry.shape
    if not dry[int(y1 * FINE), int(x1 * FINE)]:
        return -1.0
    far = np.hypot(x1 - x0, y1 - y0)
    n = int(np.ceil(far * FINE * 2)) + 1
    best = run = end = 0
    for k in range(n + 1):
        run = 0 if dry[int((y0 + (y1 - y0) * k / n) * FINE), int((x0 + (x1 - x0) * k / n) * FINE)] else run + 1
        if run > best:
            best, end = run, k
    if best == 0 or end == best - 1:  # none, or a home that itself lies in water: it may come ashore
        return 0.0
    wide = 1000 * far * best / n
    if wide > round_m:
        return wide
    a, b = (end - best) / n, (end + 1) / n
    r0, q0, r1, q1 = int((y0 + (y1 - y0) * a) * FINE), int((x0 + (x1 - x0) * a) * FINE), int((y0 + (y1 - y0) * b) * FINE), int((x0 + (x1 - x0) * b) * FINE)
    k = int(round_m / 1000 * FINE / 2)
    top, left, m = (r0 + r1) // 2 - k, (q0 + q1) // 2 - k, 2 * k + 1
    if not (top <= r0 < top + m and left <= q0 < left + m and top <= r1 < top + m and left <= q1 < left + m):
        return wide
    been, line = np.zeros((m, m)), np.empty((m * m * 8, 2), np.int64)
    been[:] = np.inf
    been[r0 - top, q0 - left] = 0
    line[0], first, last = (r0 - top, q0 - left), 0, 1
    while first < last:
        v, u = line[first]
        first += 1
        for dv in (-1, 0, 1):
            for du in (-1, 0, 1):
                p, q = v + dv, u + du
                d = been[v, u] + np.hypot(dv, du)
                if 0 <= p < m and 0 <= q < m and 0 <= p + top < ny and 0 <= q + left < nx and dry[p + top, q + left] and d < been[p, q] and d * 1000 / FINE <= round_m and last < len(line):
                    been[p, q] = d
                    line[last] = p, q
                    last += 1
    return 0.0 if been[r1 - top, q1 - left] < np.inf else wide


@njit(cache=True, parallel=True)
def step(who, sex, age, x, y, room, past, seed, year, live, calve, years, row, more, pull, wander, leave, looks, mate, drift, reach, dry, inland, swim, go, thin):
    ny, nx = room.shape
    n = len(who)
    heads, stags = np.zeros((ny, nx)), np.zeros((ny, nx), np.bool_)
    for i in range(n):
        v, u = int(y[i]), int(x[i])
        heads[v, u] += 1
        stags[v, u] |= sex[i] == 1 and age[i] >= 3
    crowd, sire, flow = np.log1p(crowding(heads, room)), np.zeros((ny, nx), np.bool_), pulls(past, room, reach)
    few = np.zeros((ny, nx), np.bool_)
    for v in range(ny):
        for u in range(nx):
            if heads[v, u] == 0:
                continue
            sire[v, u] = stags[max(0, v - mate) : v + mate + 1, max(0, u - mate) : u + mate + 1].any()
            few[v, u] = thin < 1 and heads[max(0, v - mate) : v + mate + 1, max(0, u - mate) : u + mate + 1].sum() < 6
    tired = np.log1p(wear(past, room))
    # Each part writes to its own stretch, wide enough for all its deer and a calf a hind; then they are closed up in order.
    cut = np.array([n * p // PARTS for p in range(PARTS + 1)])
    first, last, swam = np.zeros(PARTS + 1, np.int64), np.zeros(PARTS, np.int64), np.zeros((PARTS, 4), np.int64)
    shore = dry.size > 0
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
            lives = draw(seed, me, year, LIVE) < 1 / (1 + np.exp(-(live[c, 0] + live[c, 1] * crowd[v, u] + live[c, 2] * tired[v, u] + shift[c] + blur - (AGEING * (age[i] - AT[sex[i]]) if k == 4 else 0.0))))
            calf = sex[i] == 0 and k > 0 and sire[v, u] and draw(seed, me, year, CALVE) < (thin if few[v, u] else 1.0) / (1 + np.exp(-(min(calve[k, 0] + calve[k, 1] * crowd[v, u] + calve[k, 2] * tired[v, u], TOP[k]) + shift[10 + k] + blur)))
            if not (lives or calf):
                continue
            tx, ty = x[i], y[i]
            gone = False
            if go[3] > 0 and age[i] == 1 and lives:
                full = min((np.exp(crowd[v, u]) - 1) / go[6], 1.0)
                gone = draw(seed, me, year, GO) < (go[0] if sex[i] == 0 else 1 / (1 + np.exp(-(go[1] + go[2] * (0.1 + 0.8 * full)))))
            if gone:
                far, best = go[3] - (go[4] + (go[5] - go[4]) * full) * (go[10] if sex[i] == 0 else 1.0) * np.log(draw(seed, me, year, HOW_FAR)), 1e30
                for q in range(int(go[9])):
                    turn = 2 * np.pi * draw(seed, me, year, RING + q)
                    a, b = x[i] + far * np.cos(turn), y[i] + far * np.sin(turn)
                    if go[8] > 0:
                        b = b % ny
                    if 0 <= a < nx and 0 <= b < ny and room[int(b), int(a)] > 0 and (not shore or dry[int(b * FINE), int(a * FINE)]):
                        crush = (1 + heads[int(b), int(a)]) / room[int(b), int(a)]
                        if crush < best:
                            best, tx, ty = crush, a, b
                if best < 1e30 and draw(seed, me, year, ROAD) < go[7]:
                    lives = calf = False
            elif sex[i] == 1 and age[i] == 1:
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
                far = np.hypot(w[0], w[1])
                more_far = (FROM - BEYOND[g] * np.log(draw(seed, me, year, TAIL))) / far if far > FROM else 1.0
                a = x[i] + drift * (pull[g] * flow[v, u, 0]).sum() + w[0] * more_far
                b = y[i] + drift * (pull[g] * flow[v, u, 1]).sum() + w[1] * more_far
                if 0 <= a < nx and 0 <= b < ny and room[int(b), int(a)] > 0:
                    tx, ty = a, b
            if shore and (tx != x[i] or ty != y[i]) and not (inland[v, u] and inland[int(ty), int(tx)] and abs(tx - x[i]) <= 1 and abs(ty - y[i]) <= 1):
                wide = water(dry, x[i], y[i], tx, ty, swim[5])
                if wide < 0 or (wide > 0 and draw(seed, me, year, SWIM) >= _willing(wide, swim, sex[i])):
                    tx, ty = x[i], y[i]
                elif wide > 0 and lives:
                    swam[part, sex[i]] += 1
                    if draw(seed, me, year, SINK) < 1 - np.exp(-swim[4] * wide / 1000):
                        swam[part, 2 + sex[i]] += 1
                        lives = calf = False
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
    return (who2[:end], sex2[:end], age2[:end], x2[:end], y2[:end]), np.array([swam[:, k].sum() for k in range(4)])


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
    dry: dry land, FINE cells to a km; with it a move over water is made with the chance `swim` gives (reluctance.WATER.month, its months' part 1), else homes leap water unseen.
    leaving: how many leave home for good and how far, a Leaving; none: no hind does, and stags by the fine model's assumed 3 km.
    drift: how readily homes shift, 1 as in the fine model. mate: cells within which a stag is found. reach: cells within which a trip counts.
    thin: calving where fewer than six deer are within `mate`, over what the rates give; for trials only."""

    def __init__(self, sex, age, x, y, room, rates, seed=0, year=0, mate=2, drift=1.0, reach=11, who=None, past=None, sharing=None, dry=None, swim=None, leaving=None, thin=1.0):
        n = len(sex)
        self.deer = (np.arange(n) if who is None else np.asarray(who, np.int64), np.asarray(sex, np.int8), np.asarray(age, np.int16), np.asarray(x, float), np.asarray(y, float))
        self.room, self.r, self.seed, self.year, self.mate, self.drift, self.reach = np.asarray(room, float), rates, seed, year, mate, drift, reach
        self.past = np.zeros(self.room.shape) if past is None else np.array(past, float)  # deer in each cell of late years; none: ground no deer has grazed
        self.sharing, self.thin = sharing, thin
        self.dry = np.zeros((0, 0), bool) if dry is None else np.ascontiguousarray(dry, bool)
        self.inland = np.zeros(self.room.shape, bool)  # dry in this cell and the eight round it
        if dry is not None:
            ny, nx = self.room.shape
            self.inland = around(1.0 - self.dry.reshape(ny, FINE, nx, FINE).mean((1, 3)), 1) < 1e-9
        self.swim = (*WATER.month(5)[:3], 1.0, *WATER.month(5)[4:]) if swim is None else swim
        self.leaving = (0.0,) * 11 if leaving is None else leaving.flat()
        self.swam = np.zeros(4, np.int64)  # over the last year: hinds and stags that crossed water, and of them the drowned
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
            self.deer, self.swam = step(*self.deer, self.room, self.past, self.seed, self.year, r.live, r.calve, r.years, *self.luck(), r.pull, r.wander, r.leave, r.looks, self.mate, self.drift, self.reach, self.dry, self.inland, self.swim, self.leaving, self.thin)
        self.year += 1


def save(path, rates):
    np.savez_compressed(path, **rates._asdict())


def load(path):
    z = np.load(path)
    return Rates(**{k: z[k] if z[k].ndim else z[k].item() for k in Rates._fields})
