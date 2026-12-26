"""A made-up 10 km square with seasons, standing in for a grower. Numbers and sources: docs/food.md and docs/evidence.md."""

from dataclasses import dataclass

import numpy as np

from .herd import MONTH_DAYS, Food, Land

KINDS = ("green", "dead", "heather", "browse")
GROUNDS = ("grassland", "heath", "wet", "wood")
#                     J  F  M     A     M     J     J     A     S     O     N  D
GROW = np.array([0, 0, 0.01, 0.06, 0.18, 0.25, 0.22, 0.13, 0.10, 0.05, 0, 0])
# Share lost a month where nothing grazes.
LOSS = np.array([
    [0.15, 0.12, 0.10, 0.05, 0.08, 0.10, 0.12, 0.15, 0.20, 0.30, 0.30, 0.20],
    [0.08, 0.08, 0.08, 0.15, 0.25, 0.25, 0.25, 0.25, 0.20, 0.10, 0.08, 0.08],
    [0.08] * 12,
    [0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.10, 0.30, 0.20, 0.05],
])  # fmt: skip
# Share of the floor's green lost a month under closed crowns, and of its dead: set so that a floor of 800 kg/ha a year holds some 480 in August, 140 at the start of November, 75 of December and 50 in January and February,
# as counted under oak, hornbeam and beech (Alice Holt, Poland); nobody weighed its dead, which the reviews say is next to none.
FLOOR_LOSS, FLOOR_DEAD = np.array([0.10, 0.10, 0.10, 0.05, 0.08, 0.10, 0.12, 0.20, 0.45, 0.60, 0.45, 0.25]), 0.9
HEATHER = (1770.0 / 1300.0, 0.034)  # with Supply.stand: growth on heath over that of Supply.heath, and share lost a month, so that heath holds some 4 t/ha
MIRE = np.array([0, 0, 0, 0.05, 0.08, 0.10, 0.12, 0.15, 0.20, 0.30, 0.67, 0])  # same, green on wet ground
DIGEST = np.array([
    [0.63, 0.64, 0.63, 0.63, 0.69, 0.69, 0.69, 0.63, 0.63, 0.63, 0.63, 0.63],
    [0.28, 0.27, 0.30, 0.30, 0.32, 0.32, 0.32, 0.30, 0.30, 0.28, 0.28, 0.25],
    [0.465, 0.465, 0.465, 0.465, 0.56, 0.56, 0.56, 0.48, 0.465, 0.465, 0.465, 0.465],
    [0.45, 0.45, 0.45, 0.50, 0.60, 0.60, 0.58, 0.55, 0.52, 0.48, 0.45, 0.45],
])  # fmt: skip
DIET = np.array([0.52, 0.49, 0.49, 0.60, 0.71, 0.72, 0.70, 0.67, 0.64, 0.61, 0.58, 0.55])  # grass as hill sheep picked it
# Live and dead hill grass by month, from diets sampled on it: May to November the line through nine of sheep and cattle, all live 0.80 and all dead 0.45 (Grant 1985, Hodgson 1991);
# January to March 0.60 to 0.65 and 0.35 to 0.40 (Eadie & Black 1968, by way of Sibbald 1979); April and December lie between, assumed.
WORTH = np.array([[0.625, 0.625, 0.625, 0.71, 0.80, 0.80, 0.80, 0.80, 0.80, 0.80, 0.80, 0.71], [0.375, 0.375, 0.375, 0.41, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.45, 0.41]])
AIR = np.array([5.0, 4.8, 5.8, 7.4, 9.7, 12.0, 13.3, 13.5, 12.2, 10.4, 7.1, 5.9])  # Tiree 1960 to 1985, C
AIR_SD = np.array([1.2, 1.2, 0.9, 0.8, 0.8, 0.8, 0.7, 0.7, 0.6, 0.9, 0.9, 1.0])
SHELTER = np.array([0.2, 0.1, 0.0, 0.7])


@dataclass(frozen=True)
class Supply:
    grassland: float = 3500.0  # kg/ha a year
    heath: tuple = (700.0, 1300.0)  # grass, heather
    wet: tuple = (1800.0, 200.0)
    wood: tuple = (800.0, 150.0)  # grass, browse
    berry: float = 0.0  # bilberry and cowberry under trees, kg/ha of wood a year, standing, lost and digested as heather
    cover: tuple = (0.15, 0.45, 0.30, 0.10)
    pick: float = 0.0  # added to the digestibility of green
    dead: float = 0.0  # and of dead
    diet: float = 0.0  # 1: grass is worth what hill sheep's diet was, month by month, not its live blades alone
    worth: float = 0.0  # 1: live and dead grass are worth what WORTH has, before pick and dead are added
    heather: float = 0.0  # and of heather
    bare: float = 0.0  # 1: the floor under trees dies back in autumn as counted ones do; 0: as open grass does
    thick: float = 0.0  # 1: grass and heather are bitten at their thickness on the ground they grow on, not over the whole cell
    stand: float = 0.0  # 1: heather at its measured green mass on heath and wet ground and none on greens
    life: float = 800.0  # degree-days a leaf lives
    fresh: float = 0.15  # digestibility lost over that life
    leaf: float = 0.033 * 0.68  # m2 of leaf in a g of green
    stubble: float = 0.2  # layers of leaf that always remain, assumed
    mire: bool = True  # grass of wet ground dies back in November, as on Holland's rush mire (fig. 5.13)
    patch: float = 0.0  # spread of growth between places about 1 km across
    bramble: float = 0.0  # 1: weald's bramble grows among its ground plants, and its leaf is on offer; wealdplants' real places alone
    by_place: float = 0.0  # 1: the deer feel each cell's own air and not the mean of the land; wealdplants' real places alone
    snow: float = 0.0  # 1: snow lies by snow.py, by cell; the same places
    chill: float = 1.0  # degrees taken off for height
    wind: float = 4.0  # and for wind at a deer's height
    vary_growth: float = 0.21  # spread between years: 0.22 and about 0.21 near Kirkton
    warmth: float = 0.055  # the part of it that warmth over 4 degrees makes at Tiree
    vary_air: float = 1.0  # times Tiree's


def smooth(rng, n, width):
    n = n if np.ndim(n) else (n, n)
    f = np.fft.rfftn(rng.standard_normal(n))
    ky, kx = np.fft.fftfreq(n[0])[:, None], np.fft.rfftfreq(n[1])[None]
    v = np.fft.irfftn(f * np.exp(-2 * (np.pi * width) ** 2 * (kx**2 + ky**2)), n, axes=(0, 1))
    return (v - v.mean()) / v.std()


def spread(mass, ground):
    """Share of a cell that a food stands on, told by what a mouthful of it finds round it: mass of it by kind of ground, kg/ha of cell, and the share of each ground, both (..., ground)."""
    mass, ground = np.asarray(mass, float), np.maximum(ground, 1e-9)
    dense = (mass**2 / ground).sum(-1)
    return np.where(dense > 0, np.clip(mass.sum(-1) ** 2 / np.maximum(dense, 1e-30), 1e-6, 1.0), 1.0)


class Square:
    """side: m, or north to south and west to east. Holds the age of the grass, so give each herd its own. weather, if given, maps (year, month) to air temperature."""

    def __init__(self, side=10000.0, size=100.0, seed=0, supply=Supply(), weather=None):
        self.p, self.seed, self.weather = supply, seed, weather
        fine = tuple(int(a // 50) for a in (side if np.ndim(side) else (side, side)))
        rng = np.random.default_rng([seed, 1])
        wet, tree = smooth(rng, fine, 500 / 50), smooth(rng, fine, 300 / 50)
        # Valley order: grassland on the lowest ground, wet ground next, heath above, woods in patches.
        ground = np.full(fine, -1)
        ground[tree >= np.quantile(tree, 1 - supply.cover[3])] = 3
        rest = ground < 0
        g, h, w = supply.cover[:3]
        q = np.quantile(wet[rest], [g / (g + h + w), (g + w) / (g + h + w)])
        ground[rest] = np.where(wet[rest] < q[0], 0, np.where(wet[rest] < q[1], 2, 1))
        f = int(size // 50)
        n = (fine[0] // f, fine[1] // f)
        blocks = ground[: n[0] * f, : n[1] * f].reshape(n[0], f, n[1], f)
        self.cover = np.stack([(blocks == i).mean((1, 3)) for i in range(4)], -1)
        self.land = Land(size, self.cover @ SHELTER, np.ones(n, bool))
        yearly = np.zeros((4, 4))
        yearly[0, 0] = supply.grassland
        yearly[1, 0], yearly[1, 2] = supply.heath
        yearly[1, 2] *= HEATHER[0] if supply.stand else 1.0
        yearly[2, 0], yearly[2, 2] = supply.wet
        yearly[3, 0], yearly[3, 3] = supply.wood
        yearly[3, 2] = supply.berry
        self.yearly, self.over = self.cover @ yearly, self._over(yearly)
        if supply.patch:
            self.yearly *= self.rich()[..., None]
        self.under = self.cover[..., 3] * yearly[3, 0] / np.maximum((self.cover @ yearly)[..., 0], 1e-9)
        self.wet = self.cover[..., 2] * yearly[2, 0] / np.maximum((self.cover @ yearly)[..., 0], 1e-9) * supply.mire
        self._ungrazed()

    def rich(self):
        """Growth of each place against the usual, for good."""
        z = smooth(np.random.default_rng([self.seed, 4]), self.land.shape, 500 / self.land.size)
        return np.exp(self.p.patch * z - self.p.patch**2 / 2)

    def _over(self, yearly):
        """What spread() has of green, dead and heather; browse is told plant by plant."""
        if not self.p.thick:
            return 1.0
        grass, heather = (spread(self.cover * yearly[:, k], self.cover) for k in (0, 2))
        return np.stack([grass, grass, heather, np.ones_like(grass)], -1)

    def _loss(self, m):
        loss = np.empty(self.yearly.shape)
        loss[:] = LOSS[:, m]
        loss[..., 0] += self.wet * (MIRE[m] - LOSS[0, m])
        if self.p.bare:  # by the part of what stands that is under trees; the open ground's grass keeps its own
            live, dead = self.floor[m]
            loss[..., 0] = live * FLOOR_LOSS[m] + (1 - live) * self._open_loss(m)
            loss[..., 1] = dead * FLOOR_DEAD + (1 - dead) * LOSS[1, m]
        if self.p.stand:
            loss[..., 2] = HEATHER[1]
        return loss

    def _open_loss(self, m):
        return LOSS[0, m] + self.wet / np.maximum(1 - self.under, 1e-9) * (MIRE[m] - LOSS[0, m])

    def _floor(self):
        """Share under trees of the cell's live grass, with the month's growth, and of its dead, by month: the two grounds grown apart where nothing grazes."""
        grown, live, dead, out = np.stack([self.under, 1 - self.under]), 0.0, 0.0, {}
        for t in range(72):
            m = t % 12
            live = live + grown * GROW[m]
            out[m] = tuple(v[0] / np.maximum(v.sum(0), 1e-12) for v in (live, dead + 0 * live))
            gone = live * np.stack([np.full_like(self.under, FLOOR_LOSS[m]), self._open_loss(m)])
            live, dead = live - gone, dead * (1 - np.array([FLOOR_DEAD, LOSS[1, m]])).reshape(2, *[1] * self.under.ndim) + gone
        return out

    def _ungrazed(self):
        """Stock and grass age by month where nothing grazes, in the mean year."""
        self.floor = self._floor() if self.p.bare else None
        s, age, self.old, self.stood = np.zeros_like(self.yearly), np.zeros(self.land.shape), np.zeros((12, *self.land.shape)), {}
        for t in range(72):
            m = t % 12
            self.old[m], self.stood[m] = age, s.copy()
            g = self.yearly * GROW[m]
            age = self._older(age, s[..., 0] + g[..., 0], g[..., 0], m, AIR[m])
            gone = (s + g) * self._loss(m)
            s = s + g - gone
            s[..., 1] += gone[..., 0]
        self.age, self.last = None, None

    def _growth(self, m, stock, much):
        """The measured growth, less where grazing leaves less leaf to catch the light than ungrazed grass has."""
        light = lambda kg: 1 - np.exp(-0.6 * np.maximum(self.p.leaf * kg / 10, self.p.stubble))
        g = self.yearly * GROW[m] * much
        g[..., 0] *= np.minimum(1, light(stock[..., 0]) / light(self.stood[m][..., 0]))
        return g

    def _older(self, age, stock, grew, m, air):
        new = np.minimum(1, grew / np.maximum(stock, 1e-9))
        warm = max(air - self.p.chill, 0) * MONTH_DAYS[m]
        return (age + warm) * (1 - new) + 0.5 * warm * new

    def year(self, y, spread=None):
        """Growth of one year against the mean, the same whatever else was asked."""
        return np.exp((self.p.vary_growth if spread is None else spread) * np.random.default_rng([self.seed, 2, y]).standard_normal())

    def air(self, month):
        y, m = divmod(month, 12)
        if self.weather is not None:
            return self.weather[y, m]
        return AIR[m] + self.p.vary_air * AIR_SD[m] * np.random.default_rng([self.seed, 3, month]).standard_normal()

    def much(self, y):
        """This year's growth against the mean. With real weather, warmth over 4 degrees from April to September gives
        its part, and chance only what that leaves of the measured spread."""
        if self.weather is None:
            return self.year(y)
        rest = max(self.p.vary_growth**2 - self.p.warmth**2, 0) ** 0.5
        warm = sum(max(self.air(12 * y + m) - 4, 0) for m in range(3, 9)) / np.maximum(AIR[3:9] - 4, 0).sum()
        return warm * self.year(y, rest)

    def food(self, month, stock) -> Food:
        """stock is what stands now, kg/ha of cell by kind."""
        y, m = divmod(month, 12)
        stock = np.asarray(stock, float)
        if self.age is None:
            self.age = self.old[m].copy()
        else:
            self.age = self._older(self.age, stock[..., 0], self.last[0], *self.last[1:])
        air = self.air(month)
        grow = self._growth(m, stock, self.much(y))
        self.last = (grow[..., 0], m, air)
        stage = lambda a: np.clip(3 * a / self.p.life, 1, 3)
        loss, digest = self._loss(m), np.empty(stock.shape)
        digest[:] = DIGEST[:, m] + np.array([self.p.pick + self.p.diet * (DIET - DIGEST[0])[m] + self.p.worth * (WORTH[0] - DIGEST[0])[m], self.p.dead + self.p.worth * (WORTH[1] - DIGEST[1])[m], self.p.heather, 0])
        loss[..., 0] *= stage(self.age) / stage(self.old[m])
        digest[..., 0] += self.p.fresh * (np.minimum(self.old[m], self.p.life) - np.minimum(self.age, self.p.life)) / self.p.life
        return Food(KINDS, grow, np.minimum(loss, 0.95), np.array([1, -1, -1, -1]), np.clip(digest, 0.15, 0.85),
                    np.array([1.0, 1.0, 0.75, 0.9]), air - self.p.chill - self.p.wind, KINDS.index("heather"), over=self.over)  # fmt: skip

    def standing(self, month=0):
        """Food standing at the start of a month if nothing had grazed it."""
        return self.stood[month % 12].copy()

    def state(self):
        return {"age": self.age, "last": self.last}

    def load(self, state):
        self.age, self.last = state["age"], state["last"]
