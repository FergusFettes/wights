"""A made-up 10 km square with seasons, standing in for a grower. Numbers and sources: docs/food.md."""

from dataclasses import dataclass

import numpy as np

from .herd import Food, Land

KINDS = ("green", "dead", "heather", "browse")
GROUNDS = ("grassland", "heath", "wet", "wood")
#                     J  F  M     A     M     J     J     A     S     O     N  D
GROW = np.array([0, 0, 0.01, 0.06, 0.18, 0.25, 0.22, 0.13, 0.10, 0.05, 0, 0])
LOSS = np.array([
    [0.15, 0.12, 0.10, 0.05, 0.08, 0.10, 0.12, 0.15, 0.20, 0.30, 0.30, 0.20],
    [0.08, 0.08, 0.08, 0.15, 0.25, 0.25, 0.25, 0.25, 0.20, 0.10, 0.08, 0.08],
    [0.08] * 12,
    [0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.10, 0.30, 0.20, 0.05],
])  # fmt: skip
DIGEST = np.array([
    [0.54, 0.54, 0.54, 0.62, 0.68, 0.68, 0.63, 0.61, 0.58, 0.56, 0.54, 0.54],
    [0.38] * 12,
    [0.465] * 12,
    [0.45, 0.45, 0.45, 0.50, 0.60, 0.60, 0.58, 0.55, 0.52, 0.48, 0.45, 0.45],
])  # fmt: skip
COLD = np.array([9, 9, 7, 4, 1, 0, 0, 0, 1, 3, 6, 8.0])  # assumed, degrees below comfort for a wet windy hill
SHELTER = np.array([0.2, 0.1, 0.0, 0.7])


@dataclass(frozen=True)
class Supply:
    grassland: float = 3500.0  # kg/ha a year
    heath: tuple = (700.0, 1300.0)  # grass, heather
    wet: tuple = (1800.0, 200.0)
    wood: tuple = (800.0, 150.0)  # grass, browse
    cover: tuple = (0.15, 0.45, 0.30, 0.10)
    pick: float = 0.0  # added to the digestibility of green
    dead: float = 0.38
    half: float = 300.0
    vary_growth: float = 0.12  # spread between years, assumed
    vary_cold: float = 0.25


def smooth(rng, n, width):
    f = np.fft.rfftn(rng.standard_normal((n, n)))
    ky, kx = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]
    v = np.fft.irfftn(f * np.exp(-2 * (np.pi * width) ** 2 * (kx**2 + ky**2)), (n, n), axes=(0, 1))
    return (v - v.mean()) / v.std()


class Square:
    def __init__(self, side=10000.0, size=100.0, seed=0, supply=Supply()):
        self.p, self.seed = supply, seed
        fine = int(side // 50)
        rng = np.random.default_rng([seed, 1])
        wet, tree = smooth(rng, fine, 500 / 50), smooth(rng, fine, 300 / 50)
        # Valley order: grassland on the lowest ground, wet ground next, heath above, woods in patches.
        ground = np.full((fine, fine), -1)
        ground[tree >= np.quantile(tree, 1 - supply.cover[3])] = 3
        rest = ground < 0
        g, h, w = supply.cover[:3]
        q = np.quantile(wet[rest], [g / (g + h + w), (g + w) / (g + h + w)])
        ground[rest] = np.where(wet[rest] < q[0], 0, np.where(wet[rest] < q[1], 2, 1))
        f = int(size // 50)
        n = fine // f
        blocks = ground[: n * f, : n * f].reshape(n, f, n, f)
        self.cover = np.stack([(blocks == i).mean((1, 3)) for i in range(4)], -1)
        self.land = Land(size, self.cover @ SHELTER, np.ones((n, n), bool))
        yearly = np.zeros((4, 4))
        yearly[0, 0] = supply.grassland
        yearly[1, 0], yearly[1, 2] = supply.heath
        yearly[2, 0], yearly[2, 2] = supply.wet
        yearly[3, 0], yearly[3, 3] = supply.wood
        self.yearly = self.cover @ yearly

    def year(self, y):
        """Growth and cold of one year against the mean, the same whatever else was asked."""
        a, b = np.random.default_rng([self.seed, 2, y]).standard_normal(2)
        return np.exp(self.p.vary_growth * a), np.exp(self.p.vary_cold * b)

    def food(self, month) -> Food:
        y, m = divmod(month, 12)
        grow, _ = self.year(y)
        _, cold = self.year(y + (m >= 6))  # one winter, one draw
        d = DIGEST[:, m].copy()
        d[0] += self.p.pick
        d[1] = self.p.dead
        return Food(KINDS, self.yearly * GROW[m] * grow, LOSS[:, m], np.array([1, -1, -1, -1]), d,
                    np.array([1.0, 0.8, 0.7, 0.8]), np.full(4, self.p.half), np.array([1.0, 1.0, 0.75, 0.9]), COLD[m] * cold)  # fmt: skip

    def standing(self, month=0, years=4):
        """Food standing at a date if nothing had grazed it."""
        s = np.zeros_like(self.yearly)
        for t in range(month - 12 * years, month):
            s += self.yearly * GROW[t % 12]
            gone = s * LOSS[:, t % 12]
            s -= gone
            s[..., 1] += gone[..., 0]
        return s
