"""Sheep as a flock of a given number, not as animals: what they eat each month comes off the ground before the deer choose. Off unless graze() is called."""

from typing import NamedTuple

import numpy as np

from .herd import MG, MONTH_DAYS, Herd
from .standin import KINDS

EWE = 1.4  # kg dry a day: 65 g per kg^0.75 at 60 kg, that weight assumed
LAMB = 0.73  # the same at 25 kg, the mean of May to September; milk is not taken off
LAMBS = (4, 5, 6, 7, 8)  # months, from 0, in which there are lambs on the hill
# Share of dead grass eaten as readily as live, by month: none from May to September, all from November to March; April and October between, assumed
DEAD_TOO = np.array([1, 1, 1, 0.5, 0, 0, 0, 0, 0, 0.5, 1, 1])
HERBAGE, HEATHER_PART = np.array([250.0, 500, 800, 1000]), np.array([0.60, 0.30, 0.10, 0.04])  # kg/ha of grass, live and dead, and heather's part of what sheep eat beside it


class Grazed(NamedTuple):
    eaten: np.ndarray  # kg (ny, nx, kind)
    short: float  # kg the flock wanted and did not find: hay, or hunger; nobody here is thinner for it


def graze(herd: Herd, ewes, lambs: float = 1.0, names: tuple = KINDS, twig: float = 0.0) -> Grazed:
    """Let a flock eat for the month about to be lived; call it before the grower is asked for that month's food and before herd.step.
    ewes: grown sheep per km2 of walkable land, spread by the live grass that stands; or (ny, nx), per km2 of each cell, where they are known to be. Call it with 0, or not at all, in months they are off the hill.
    lambs: for each ewe, May to September. names: the grower's kinds, in order.
    twig: how readily browse is taken beside live grass, by the weight that stands; 0 leaves it alone, which real sheep do not do, and no measure is held."""
    m, (ny, nx) = herd.month % 12, herd.land.shape
    stock, walk = herd.standing, np.asarray(herd.land.walkable, bool)
    ewes = np.asarray(ewes, float)
    if (ewes < 0).any() or lambs < 0:
        raise ValueError("fewer than no sheep")
    live, dead, heath = ([k for k, w in enumerate(names) if w in of] for of in (("green", "grass", "wet grass"), ("dead",), ("heather",)))
    browse = [k for k, w in enumerate(names) if w == "browse"] if twig else []
    free = np.maximum(stock - herd.s.leave, 0) * walk[..., None]  # kg per ha that can be bitten off
    free[..., browse] = stock[..., browse] * walk[..., None]
    want = ewes * herd.ha / 100 * MONTH_DAYS[m] * (EWE + LAMB * lambs * (m in LAMBS))  # kg a cell
    if ewes.ndim == 0:
        by = free[..., live].sum(-1)
        by = by if by.sum() > 0 else walk.astype(float)
        want = want * walk.sum() * by / max(by.sum(), 1e-9)
    want = np.broadcast_to(want, (ny, nx)) * walk / herd.ha  # kg per ha
    likes = np.zeros_like(stock)
    likes[..., live] = free[..., live]
    likes[..., dead] = free[..., dead] * DEAD_TOO[m]
    likes[..., browse] = twig * free[..., browse]
    grass = likes.sum(-1)
    part = np.interp(stock[..., live + dead].sum(-1), HERBAGE, HEATHER_PART) * (free[..., heath].sum(-1) > 0)
    part = np.where(grass > 0, part, 1.0)
    first = likes * ((1 - part) * want / np.maximum(grass, 1e-9))[..., None]
    first[..., heath] = free[..., heath] * (part * want / np.maximum(free[..., heath].sum(-1), 1e-9))[..., None]
    first = np.minimum(first, free)
    can = np.zeros(len(names))
    can[live + dead + heath] = 1  # what one food does not give is sought in the others, as they stand
    rest = (free - first) * can
    more = rest * np.minimum(1, np.maximum(want - first.sum(-1), 0) / np.maximum(rest.sum(-1), 1e-9))[..., None]
    took = np.minimum(np.floor((first + more).reshape(-1, len(names)) * herd.ha * MG).astype(np.int64), herd.stock)
    herd.stock = herd.stock - took
    herd.food_book[2] += took.sum(0)
    eaten = took.reshape(ny, nx, -1) / MG
    return Grazed(eaten, max(float((want * herd.ha).sum() - eaten.sum()), 0.0))
