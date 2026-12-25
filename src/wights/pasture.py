"""The stand-in food laid on somebody else's ground: open land in three kinds, trees by their cover, and the browse small trees offer. All of it may change from year to year; what stands is the herd's to keep."""

from dataclasses import replace

import numpy as np

from .standin import AIR, AIR_SD, GROW, HEATHER, KINDS, SHELTER, Square, Supply


class Pasture(Square):
    """land: a herd.Land. grassland, heath, wet: shares of each cell were it bare of trees, adding up to its dry land."""

    def __init__(self, land, grassland, heath, wet, seed=0, supply=Supply(chill=0.0)):
        self.p, self.seed, self.weather, self.land = supply, seed, None, land
        self.open = np.stack([np.broadcast_to(np.asarray(v, float), land.shape) for v in (grassland, heath, wet)], -1)
        self.age = self.last = None
        self.lay(np.zeros(land.shape))

    def lay(self, crowns, browse=None, air=AIR):
        """crowns: share of each cell under trees. browse: kg dry/ha of cell a year within reach (browse.offer), else the supply's own under crowns. air: C by month."""
        kept, p = (self.age, self.last), self.p
        self.mean_air = np.asarray(air, float)
        c = np.clip(crowns, 0, 1)[..., None]
        self.cover = np.concatenate([self.open * (1 - c), self.open.sum(-1, keepdims=True) * c], -1)
        self.land.shelter = self.cover @ SHELTER
        yearly = np.zeros((4, 4))
        yearly[0, 0], yearly[1, [0, 2]], yearly[2, [0, 2]], yearly[3, [0, 3]] = p.grassland, p.heath, p.wet, p.wood
        yearly[3, 2] = p.berry
        yearly[1, 2] *= HEATHER[0] if p.stand else 1.0
        self.yearly, self.over = self.cover @ yearly, self._over(yearly)
        self.under = self.cover[..., 3] * yearly[3, 0] / np.maximum(self.yearly[..., 0], 1e-9)
        self.wet = self.cover[..., 2] * yearly[2, 0] / np.maximum(self.yearly[..., 0], 1e-9) * p.mire
        if p.patch:
            self.yearly *= self.rich()[..., None]
        if browse is not None:
            self.yearly[..., 3] = browse
        self._ungrazed()
        self.age, self.last = kept

    def _ungrazed(self):
        self.floor = self._floor() if self.p.bare else None
        s, age, self.old, self.stood = np.zeros_like(self.yearly), np.zeros(self.land.shape), np.zeros((12, *self.land.shape)), {}
        for t in range(72):
            m = t % 12
            self.old[m], self.stood[m] = age, s.copy()
            g = self.yearly * GROW[m]
            age = self._older(age, s[..., 0] + g[..., 0], g[..., 0], m, self.mean_air[m])
            gone = (s + g) * self._loss(m)
            s = s + g - gone
            s[..., 1] += gone[..., 0]

    def food(self, month, stock):
        return replace(super().food(month, stock), twig=KINDS.index("browse"))

    def air(self, month):
        return self.mean_air[month % 12] + self.p.vary_air * AIR_SD[month % 12] * np.random.default_rng([self.seed, 3, month]).standard_normal()
