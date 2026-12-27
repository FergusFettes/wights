"""weald's own ground layer as the deer's food, a month at a time through runner.ground_month; what is eaten is gone from it.
Needs weald at e6bec75 or later: uv run --with "weald @ git+https://github.com/FergusFettes/weald@fdb8344" ...
Open hill only: no trees grow, and the stand-in's woods count as heath."""

import jax
import jax.numpy as jnp
import numpy as np

jax.config.update("jax_enable_x64", True)
from weald.bench.common import runner  # noqa: E402
from weald.ground.contract import Grid, SiteClass  # noqa: E402
from weald.ground.synthetic import SyntheticGround  # noqa: E402

from .herd import Food  # noqa: E402
from .standin import AIR, DIET, DIGEST, WORTH, Square, Supply, spread  # noqa: E402

KINDS = ("grass", "dead", "heather", "wet grass")  # dead is that of both grasses; bracken and dead heather are not eaten
# Heather at the green mass measured on hills, 4.3 t/ha and more (Mac Arthur 2011); growth from a blanket bog's net yearly 1.77 t/ha (1966, abstract only, may count wood); the loss is what follows from the two, not measured.
HEATHER = {("dwarf_shrub", "g"): 1770.0, ("dwarf_shrub", "loss"): 0.034}
PLACES = (SiteClass("greens", 0.2, base_status=0.9), SiteClass("heath", 0.2, base_status=0.1), SiteClass("wet", 1.0, base_status=0.1))


def thick(pasture, heather, frac):
    """Food.over by KINDS, from kg/ha of cell by ground. All grass, live and dead, has one: a deer bites it as one sward, so its thicknesses are summed."""
    grass, heather = spread(pasture, frac), spread(heather, frac)
    return np.stack([grass, grass, heather, grass], -1)


class WealdPlants(Square):
    """The stand-in's map of grounds and its weather, weald's plants. settle: years weald's plants have had before the deer come, in `start`, a month from 0."""

    thicket = None  # bramble.Thicket, where bramble is a food

    def __init__(self, side=10000.0, size=100.0, seed=0, supply=Supply(), weather=None, settle=30, rain=2000.0, start=5, traits=None):
        super().__init__(side, size, seed, supply, weather)
        c = self.cover
        self.frac = np.stack([c[..., 0], c[..., 1] + c[..., 3], c[..., 2]], -1)
        ground = SyntheticGround(Grid(*self.land.shape, size), t_mean=AIR.mean() - supply.chill, t_amp=np.ptp(AIR) / 2, precip=rain, site_fraction=self.frac, classes=PLACES)
        self.plants = runner("bins", ground, seed_rain=0.0, ground_layer="simple", ground_step="months")
        model = self.plants.model
        for (kind, trait), v in ((HEATHER if supply.stand else {}) | (traits or {})).items():  # weald's plant numbers changed by name, for a trial
            model.gl[trait] = model.gl[trait].at[list(model.gl_names).index(kind)].set(jnp.asarray(v))
        self.shrub = list(model.gl_names).index("dwarf_shrub")
        self.place = self.rich() if supply.patch else 1.0
        self.start, self.settle, self.next = start, settle, None  # next: the month the deer ask for next, once they have begun
        self.state = self.plants.init_state()
        for t in range(12 * settle + start):
            self.table = self._month(t, AIR[t % 12])
        self.k = [list(self.table["kinds"]).index(n) for n in ("grass", "dwarf_shrub", "bracken", "wet_grass")]

    def _month(self, t, air, much=1.0):
        """Month t since weald's plants began; the trees' year, empty here, closes the one before."""
        y, m = divmod(t, 12)
        if m == 0 and y > 0:
            self.state = self.plants.run(range(y - 1, y), seed=self.seed, state=self.state)[0]
        if self.p.stand:
            self.state = {**self.state, "gl_live": self.state["gl_live"].at[..., 0, self.shrub].set(0.0)}  # greens carry none
        self.state, table = self.plants.ground_month(self.state, m, y, seed=self.seed, tas_m=np.full(self.land.shape, max(air - self.p.chill, 0.0)), much=much * self.place)
        return table

    def _cells(self, x):
        """kg per ha of cell from kg per ha of stand."""
        return (np.asarray(x) * self.frac[..., None]).sum(-2)

    def _held(self):
        return self._cells(self.state["gl_live"]).copy(), self._cells(self.state["gl_dead"]).copy()

    def standing(self, month=0):
        now = self.start if self.next is None else self.next % 12
        if month % 12 != now:
            raise ValueError(f"weald's plants stand at the start of month {now}")
        (live, dead), (g, h, _, w) = self._held(), self.k
        return np.stack([live[..., g], dead[..., g] + dead[..., w], live[..., h], live[..., w]], -1)

    def food(self, month, stock) -> Food:
        """stock is what the deer left, kg/ha of cell by kind: weald's plants are set to it, then live the month."""
        if self.next is None and month % 12 == self.start:
            self.next, self.zero = month, 12 * (month // 12)
        if month != self.next:
            raise ValueError(f"month {month} asked, {self.next} is next")
        g, h, _, w = self.k
        live, dead = self._held()
        both = np.maximum(dead[..., g] + dead[..., w], 1e-30)
        if self.thicket:
            live[..., self.thorn] = self.thicket.bitten(live[..., self.thorn], self.leaf_left)
        live[..., g], live[..., h], live[..., w] = stock[..., 0], stock[..., 2], stock[..., 3]
        dead[..., g], dead[..., w] = stock[..., 1] * dead[..., g] / both, stock[..., 1] * dead[..., w] / both
        self.state = self.plants.set_ground(self.state, live, dead)
        air, m = self.air(month), month % 12
        t = self._month(12 * self.settle + month - self.zero, air, self.much(month // 12))
        self.next, self.table = month + 1, t
        grow, gone, offered = self._cells(t["growth"]), self._cells(t["to_dead"]), np.asarray(t["live"]) + np.asarray(t["to_dead"])
        dig = self._cells(t["digest_live"] * offered) / np.maximum(self._cells(offered), 1e-30)
        rotted, had = self._cells(t["decayed"]), dead + gone
        if self.thicket:
            k = self.thorn
            self.thorns = (*self.thicket.month(live[..., k], grow[..., k], gone[..., k]), np.where(dig[..., k] > 0, dig[..., k], 0.48))
        n = (*self.land.shape, len(KINDS))
        growth, loss, digest = np.zeros(n), np.zeros(n), np.zeros(n)
        pick = self.p.pick + self.p.diet * (DIET - DIGEST[0])[m] + self.p.worth * (WORTH[0] - DIGEST[0])[m]
        for i, k, more in ((0, g, pick), (2, h, self.p.heather), (3, w, pick)):
            growth[..., i] = grow[..., k]
            loss[..., i] = np.minimum(gone[..., k] / np.maximum(live[..., k] + grow[..., k], 1e-30), 0.95)
            digest[..., i] = np.where(dig[..., k] > 0, dig[..., k] + more, 0.45)
        loss[..., 1] = np.minimum((rotted[..., g] + rotted[..., w]) / np.maximum(had[..., g] + had[..., w], 1e-30), 0.95)
        dd = self._cells(np.asarray(t["digest_dead"]) * np.asarray(t["dead"])) / np.maximum(self._cells(t["dead"]), 1e-30)
        digest[..., 1] = np.where(dd[..., g] > 0, dd[..., g], 0.3) + self.p.dead + self.p.worth * (WORTH[1] - DIGEST[1])[m]
        over = 1.0
        if self.p.thick:
            on, off = (np.asarray(self.state[n]) * self.frac[..., None] for n in ("gl_live", "gl_dead"))
            over = thick(on[..., g] + on[..., w] + off[..., g] + off[..., w], on[..., h], self.frac)
        return Food(KINDS, growth, loss, np.array([1, -1, -1, 1]), np.clip(digest, 0.15, 0.85), np.array([1.0, 1.0, 0.75, 1.0]), air - self.p.chill - self.p.wind, 2, over=over)
