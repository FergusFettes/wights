"""The herd between months: columns, books, save and load."""

import hashlib
from dataclasses import dataclass, field, replace

import numpy as np

from . import engine
from .diary import OFF, Diary
from .reluctance import WATER, Water
from .species import RED_DEER, Species

MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
FIRST_DAY = np.concatenate([[0], np.cumsum(MONTH_DAYS)])
COLS = {
    "ident": np.int64, "dam": np.int64, "mother": np.int64, "group": np.int64, "sex": np.int64, "born": np.int64,
    "lean": np.int64, "fat": np.int64, "frame": np.int64, "conceived": np.int64, "womb": np.int64, "calf": np.int64,
    "hx": np.float64, "hy": np.float64, "cell": np.int64, "alive": np.bool_,
    "owed": np.float64,  # to the next count of deaths: m swum since the last, or -1 for one that has left
}  # fmt: skip
MG = 1e6

SEEN = 1 << 20  # pairs of cells whose way over the water is kept, 16 MB


def day_of(month: int) -> int:
    return 365 * (month // 12) + int(FIRST_DAY[month % 12])


@dataclass
class Land:
    size: float  # m, side of a cell
    shelter: np.ndarray  # (ny, nx), 0 to 1
    walkable: np.ndarray  # (ny, nx)
    path: np.ndarray | None = None  # (cells, cells), metres of level walking each trip is worth, inf if there is no way. None: straight lines. May be swapped between months
    trips: np.ndarray | None = None  # (cells, cells), trips made so far; filled in only where there is a path
    wet: np.ndarray | None = None  # (ny, nx), m, the shortest way across the water at a cell, 0 where dry, however small the cells. Wet cells must not be walkable
    water: Water = WATER  # how willing they are to cross it
    swims: np.ndarray = field(default_factory=lambda: np.zeros((2, 100), np.int64))  # crossings by hinds and stags, by width in steps of 50 m, the last one 4,950 m or more

    def __post_init__(self):
        if self.size > 500:
            raise ValueError(f"cells of {self.size:g} m are too wide: a hind's range is about 1,100 m in radius")
        if self.path is not None and self.trips is None:
            self.trips = np.zeros(self.path.shape, np.int64)
        if self.wet is not None and (self.walkable & (np.asarray(self.wet) > 0)).any():
            raise ValueError("wet cells must not be walkable")

    def seen(self):
        """Cells to the nearest water, a table of ways over it asked before, and the piece of ground each cell belongs to; made anew when the water, the size or the way round changes."""
        if self.wet is None:
            return np.empty(1, np.int64), np.empty(1, np.int64), np.empty(1), np.empty(1, np.int64)
        now = (np.asarray(self.wet, float).tobytes(), self.shape, self.size, self.water.round_m)
        if now != getattr(self, "_seen_for", None):
            wet = np.asarray(self.wet, float).ravel()
            self._seen_for, self._seen = now, (engine.nearest(wet, *self.shape), np.full(SEEN, -1, np.int64), np.zeros(SEEN), engine.banks(wet, *self.shape))
        return self._seen

    @property
    def shape(self):
        return self.shelter.shape


@dataclass
class Food:
    """What the grower supplies for one month. Masses in kg dry matter per ha of cell."""

    names: tuple
    growth: np.ndarray  # (ny, nx, kind)
    loss: np.ndarray  # share of the standing stock lost in the month, (kind,) or (ny, nx, kind)
    into: np.ndarray  # kind that the loss becomes, or -1
    digest: np.ndarray  # digestible share of organic matter, (kind,) or (ny, nx, kind)
    gut: np.ndarray  # how much of it fits, against grass
    air: float  # degrees C as a deer feels it in the open, wind counted; or (ny, nx), by cell
    shrub: int = -1  # the kind taken early if Species.early; any other that dies into litter, and that litter, are then the pasture
    twig: int = -1  # the kind on shrubs and trees, bitten plant by plant and mixed into the diet
    bramble: int = -1  # the kind that is leaf of bramble
    ready: float = 1.0  # how readily that is taken this month, against winter
    over: np.ndarray = 1.0  # share of the cell each kind stands on, (ny, nx, kind) or 1, by which its thickness for a bite is told
    snow: np.ndarray = ()  # cm lying on each day of the month, (days,) the same everywhere or (ny, nx, days) by cell; none given, none lies


@dataclass
class Month:
    """What a month did. eaten in kg (ny, nx, kind), presence in animal-days (ny, nx)."""

    month: int
    eaten: np.ndarray
    presence: np.ndarray
    deaths: np.ndarray  # rows of day, ident, cause, cell, age in days, sex, J left in the body, dam
    births: int
    diary: Diary | None = None  # of the animal asked about


class Herd:
    def __init__(self, land: Land, stock, seed: int = 0, month: int = 0, species: Species = RED_DEER):
        self.land, self.seed, self.month, self.s = land, seed, month, species
        self.next_id = 0
        self.a = {k: np.empty(0, t) for k, t in COLS.items()}
        self.book = np.zeros(8, np.int64)
        self.put_stock(stock)
        self.food_book = np.zeros((3, self.stock.shape[1]), np.int64)

    # ---- animals

    @property
    def n(self):
        return len(self.a["ident"])

    def add(self, sex, age_days, kg, fat_share, x, y, group=0):
        """Put animals down, independent of any mother."""
        sex = np.asarray(sex)
        n, today = len(sex), day_of(self.month)
        kg, fat_share = np.broadcast_to(kg, n).astype(float), np.broadcast_to(fat_share, n).astype(float)
        x, y = np.broadcast_to(x, n).astype(float), np.broadcast_to(y, n).astype(float)
        ny, nx = self.land.shape
        lean = (kg * (1 - fat_share) * self.s.lean_j * 1e6).astype(np.int64)
        new = dict(
            ident=self.next_id + np.arange(n), dam=-1, mother=-1, group=group, sex=sex, born=today - np.asarray(age_days),
            lean=lean, fat=kg * fat_share * self.s.fat_j * 1e6, frame=lean, conceived=-1, womb=0, calf=-1, hx=x, hy=y,
            cell=(y // self.land.size).astype(int) * nx + (x // self.land.size).astype(int), alive=True, owed=0.0,
        )  # fmt: skip
        self.a = {k: np.concatenate([self.a[k], np.broadcast_to(np.asarray(new[k]).astype(t), n)]) for k, t in COLS.items()}
        self.next_id += n

    def reorder(self, index):
        """Store the animals in another order, or drop some."""
        index = np.asarray(index)
        where = np.full(self.n + 1, -1)
        where[index] = np.arange(len(index))
        self.a = {k: v[index] for k, v in self.a.items()}
        for k in ("mother", "calf"):
            self.a[k] = where[self.a[k]]

    @property
    def kg(self):
        return self.a["lean"] / (self.s.lean_j * 1e6) + self.a["fat"] / (self.s.fat_j * 1e6)

    @property
    def fat_share(self):
        return self.a["fat"] / (self.s.fat_j * 1e6) / self.kg

    @property
    def years(self):
        return (day_of(self.month) - self.a["born"]) / 365

    # ---- food

    @property
    def ha(self):
        return self.land.size**2 / 1e4

    def put_stock(self, stock):
        """Take the grower's standing food, kg per ha (ny, nx, kind), in place of the working copy."""
        s = np.asarray(stock, float)
        self.stock = np.round(s.reshape(-1, s.shape[-1]) * self.ha * MG).astype(np.int64)

    @property
    def standing(self):
        """Food standing now, kg per ha (ny, nx, kind)."""
        return self.stock.reshape(*self.land.shape, -1) / (self.ha * MG)

    # ---- time

    def step(self, food: Food, tell: int = -1) -> Month:
        """Live through one month. tell: the ident of an animal whose days are to be written down."""
        m = self.month % 12
        n0, K = self.n, self.stock.shape[1]
        room = 2 * n0 + 1
        cols = []
        for k, t in COLS.items():
            c = np.zeros(room, t)
            c[:n0] = self.a[k]
            cols.append(c)
        ny, nx = self.land.shape
        eaten, presence = np.zeros((ny * nx, K), np.int64), np.zeros(ny * nx, np.int64)
        log = np.zeros((room, 8), np.int64)
        f = lambda v, t=float: np.ascontiguousarray(np.asarray(v, t))  # noqa: E731
        wide = lambda x: np.ascontiguousarray(np.broadcast_to(np.asarray(x, float), (ny, nx, K)).reshape(-1, K))
        grow = np.round(f(food.growth).reshape(-1, K) * self.ha * MG).astype(np.int64)
        told = Diary.blank(int(tell), day_of(self.month), MONTH_DAYS[m], self.s.looks) if tell >= 0 else None
        lies = np.atleast_1d(np.asarray(food.snow, float))
        snow = np.zeros((lies[..., 0].size if lies.ndim > 1 else 1, 31))
        snow[:, : lies.shape[-1]] = lies.reshape(len(snow), -1)
        n, next_id, dead = engine.month(
            self.s, self.seed, day_of(self.month), int(FIRST_DAY[m]), MONTH_DAYS[m], tuple(cols), n0, self.next_id,
            (ny, nx, float(self.land.size), f(self.land.shelter).ravel(), f(self.land.walkable, bool).ravel(),
             np.empty((0, 0)) if self.land.path is None else f(self.land.path), np.empty((0, 0), np.int64) if self.land.path is None else self.land.trips,
             np.empty(0) if self.land.wet is None else f(self.land.wet).ravel(), self.land.water.month(m), self.land.swims, self.land.seen()),
            (grow, wide(food.loss), f(food.into, np.int64), wide(food.digest), f(food.gut), np.atleast_1d(f(food.air)).ravel(), food.shrub, food.twig, wide(food.over), snow, food.bramble, float(food.ready)),
            self.stock, eaten, presence, self.book, self.food_book, log, (told.ident, told.places, told.days) if told else OFF,
        )  # fmt: skip
        if n < 0:
            raise RuntimeError("more births than room")
        if (self.stock < 0).any():
            raise ArithmeticError("a cell gave more food than it had")
        births, self.next_id = next_id - self.next_id, next_id
        self.month += 1
        self.a = {k: c[:n].copy() for k, c in zip(COLS, cols)}
        self.reorder(np.flatnonzero(self.a["alive"]))
        if self.n != n0 + births - dead:
            raise ArithmeticError("head count")
        return Month(self.month - 1, eaten.reshape(ny, nx, K) / MG, presence.reshape(ny, nx) / 2, log[:dead].copy(), births, told)

    def retell(self, state, food: Food, ident: int, land: Land | None = None, after: str | None = None) -> Month:
        """Live a month over from a copy of `state()` kept at its start and that month's food, with one animal's days written down. This herd and its land stay as they are.
        land: as it was that month, wherever paths, water, shelter or walkable ground have changed since; none given, today's.
        after: `digest()` as it was when the month had been lived; a month that comes out otherwise is refused, for it would give reasons the animal never had."""
        land = self.land if land is None else land
        kept = {k: None if v is None else v.copy() for k, v in (("trips", land.trips), ("swims", land.swims))}
        old = Herd(replace(land, **kept), np.zeros((*land.shape, self.stock.shape[1])), species=self.s)
        old.load(state)
        month = old.step(food, ident)
        if after is not None and old.digest() != after:
            raise ValueError("the month told over is not the month that was lived: its land, food, state or species is another")
        return month

    # ---- books and state

    def body_joules(self) -> int:
        return int(self.a["lean"].sum() + self.a["fat"].sum() + self.a["womb"].sum())

    def books(self):
        """Joules in, and joules out by where they went, since the start."""
        return dict(zip(engine.BOOK, map(int, self.book)))

    def state(self):
        head = np.array([self.month, self.next_id, self.seed], np.int64)
        return {**self.a, "stock": self.stock, "book": self.book, "food_book": self.food_book, "head": head}

    def load(self, state):
        self.a = {k: np.array(state[k]) if k in state else np.zeros(len(state["ident"]), t) for k, t in COLS.items()}
        self.stock, self.book, self.food_book = (np.array(state[k]) for k in ("stock", "book", "food_book"))
        self.month, self.next_id, self.seed = (int(v) for v in state["head"])

    def digest(self) -> str:
        """Hash of everything, the same whatever order the animals are stored in."""
        st, order = self.state(), np.argsort(self.a["ident"])
        who = np.append(self.a["ident"], -1)
        for k in COLS:
            st[k] = (who[st[k]] if k in ("mother", "calf") else st[k])[order]
        h = hashlib.sha256()
        for k in sorted(st):
            h.update(k.encode() + st[k].tobytes())
        return h.hexdigest()
