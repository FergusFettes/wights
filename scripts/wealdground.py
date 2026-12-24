"""weald's ground layer in place of the stand-in, stepped a month at a time so grazing tells on growth within the year.
Needs weald: uv run --with <weald checkout> ... Treeless ground in a wet climate, where weald's drought index is 1."""

import jax
import jax.numpy as jnp
import numpy as np
from weald.processes import ground_layer as gl

from wights.herd import Food, Land
from wights.standin import AIR, SHELTER, Square, Supply

jax.config.update("jax_enable_x64", True)
KINDS = ("grass", "dead", "heather", "wet grass")  # dead is that of both grasses; bracken and dead heather are not eaten
#          greens, heath, wet ground, wood: weald's wetness and base status, and light on the floor
WET, BASE, FLOOR = np.array([0.2, 0.2, 1.0, 0.2]), np.array([0.9, 0.1, 0.1, 0.5]), np.array([1.0, 1.0, 1.0, 0.11])


@jax.jit
def _month(gs, warm, floor, site, on, p):
    return gl.year(gs, warm, floor, site, on, p)[0]


class WealdSquare(Square):
    """The stand-in's places and weather, weald's plants. traits scales or replaces weald's traits, {name: f(array)}.
    age: years the ground has had for heather and bracken to arrive, by weald's yearly chances (947e36f); None: both everywhere."""

    def __init__(self, side=10000.0, size=100.0, seed=0, supply=Supply(), weather=None, traits=None, bracken=True, age=None):
        super().__init__(side, size, seed, supply, weather)
        names, p, _ = gl.load()
        self.k = [names.index(n) for n in ("grass", "dwarf_shrub", "bracken", "wet_grass")]
        for t, f in (traits or {}).items():
            p[t] = f(p[t].copy())
        if not bracken:
            p["g"][self.k[2]] = 0
        self.gl, self.frac = p, jnp.asarray(self.cover)
        site = gl.site_factor(np.ones((4, 1)), WET[:, None], BASE[:, None], p)
        # four mixes of plants: heather (bit 1) and bracken (bit 2) arrived or not
        mixes = np.ones((4, 4, len(names)))
        mixes[[0, 2], :, self.k[1]] = 0
        mixes[[0, 1], :, self.k[2]] = 0
        lead = self.land.shape
        come = np.ones((2, *lead, 4), bool)
        if age is not None:
            u = np.random.default_rng([seed, 11]).random(come.shape)
            come = u < 1 - (1 - p["arrive"][self.k[1:3]])[:, None, None, None] ** age
        self.mix = come[0] + 2 * come[1]
        self.site = jnp.asarray((site * mixes)[self.mix, np.arange(4)])
        self.floor, self.on = jnp.broadcast_to(FLOOR, (*lead, 4)), jnp.ones((*lead, 4))
        # eight ungrazed mean years, on one cell of each mix and ground
        gs, self.start = gl.init((4,), 4, len(names)), {}
        for t in range(96):
            if t >= 84:
                self.start[t - 84] = gs
            gs, _ = self._step(gs, t % 12, AIR[t % 12], 1.0, jnp.broadcast_to(FLOOR, (4, 4)), jnp.ones((4, 4)), jnp.asarray(site * mixes))
        self.gs = None

    def _step(self, gs, m, air, much, floor, on, site):
        """One month: a year of weald's whose other months neither grow, die back nor warm."""
        p = dict(self.gl)
        for k in ("grow", "loss", "decay", "digest_live", "digest_dead"):
            p[k] = np.zeros_like(self.gl[k])
            p[k][:, 0] = self.gl[k][:, m]
        p["g"] = self.gl["g"] * much
        warm = np.zeros((1,) * floor.ndim + (12,))
        warm[..., 0] = max(air - self.p.chill, 0) * gl.MONTH_DAYS[m] / gl.MONTH_DAYS[0]
        gs = _month(gs, jnp.asarray(warm), floor, site, on, {k: jnp.asarray(v) for k, v in p.items()})
        first = np.asarray(gs["gl_month"][..., 0, :])
        return gs, {k: first[..., i] for i, k in enumerate(gl.FIELDS)}

    def _cells(self, x):
        return (np.asarray(x) * self.cover[..., None]).sum(-2)

    def standing(self, month=0):
        s = self.start[month % 12]
        live, dead = (self._cells(np.asarray(s[k])[self.mix, np.arange(4)]) for k in ("gl_live", "gl_dead"))
        g, h, _, w = self.k
        return np.stack([live[..., g], dead[..., g] + dead[..., w], live[..., h], live[..., w]], -1)

    def food(self, month, stock) -> Food:
        y, m = divmod(month, 12)
        g, h, _, w = self.k
        if self.gs is None:
            self.gs = {k: jnp.asarray(np.asarray(v)[self.mix, np.arange(4)]) for k, v in self.start[m].items()}
        live, dead = self._cells(self.gs["gl_live"]).copy(), self._cells(self.gs["gl_dead"]).copy()
        both = np.maximum(dead[..., g] + dead[..., w], 1e-30)
        live[..., g], live[..., h], live[..., w] = stock[..., 0], stock[..., 2], stock[..., 3]
        dead[..., g], dead[..., w] = stock[..., 1] * dead[..., g] / both, stock[..., 1] * dead[..., w] / both
        self.gs = gl.set_closing(self.gs, jnp.asarray(live), jnp.asarray(dead), self.frac)
        air = self.air(month)
        self.gs, t = self._step(self.gs, m, air, self.much(y), self.floor, self.on, self.site)
        grow, gone = self._cells(t["growth"]), self._cells(t["to_dead"])
        offered = t["live"] + t["to_dead"]
        dig = self._cells(t["digest_live"] * offered) / np.maximum(self._cells(offered), 1e-30)
        n = len(KINDS)
        growth, loss, digest = np.zeros((*self.land.shape, n)), np.zeros((*self.land.shape, n)), np.zeros((*self.land.shape, n))
        for i, k, more in ((0, g, self.p.pick), (2, h, self.p.heather), (3, w, self.p.pick)):
            growth[..., i] = grow[..., k]
            loss[..., i] = np.minimum(gone[..., k] / np.maximum(live[..., k] + grow[..., k], 1e-30), 0.95)
            digest[..., i] = np.where(dig[..., k] > 0, dig[..., k] + more, self.gl["digest_live"][k, m] + more)
        loss[..., 1], digest[..., 1] = self.gl["decay"][g, m], self.gl["digest_dead"][g, m] + self.p.dead
        return Food(KINDS, growth, loss, np.array([1, -1, -1, 1]), np.clip(digest, 0.15, 0.85), np.array([1.0, 1.0, 0.75, 1.0]),
                    air - self.p.chill - self.p.wind, 2)  # fmt: skip


__all__ = ["WealdSquare", "KINDS", "SHELTER"]
