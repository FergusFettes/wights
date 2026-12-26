"""The arena's trees one by one, and entering by the seed that lands (weald 1d28e7b, for boxes): each kind of ground of a cell is one patch of 900 m2 that speaks for all of it.
Starts from the very trees the size classes hold, whole trees by chance, as palimpsest's tools/rannoch/singles.py."""

import jax
import jax.numpy as jnp
import numpy as np

from wights.arena import CROWNS, REACH, Wood

PATCH, SLOTS = 900.0, 1536  # weald's own bench
HEIGHTS = np.array([1.35, 1.6, 2.0, 2.5, 3.2, 4.0, 6.0, 10.0, 18.0])  # m, between the ten sizes the deer and the tables are told of
TODAY = CROWNS["crowded"] | dict(young_light="counted", young_p0=0.05, young_m=10.0, young_k="today", young_hazel_l0=0.026, young_hazel_seed=0.05, growth_budget="light", light_even=True,
                                 mortality=("background_max_age", "slow_growth_forclim", "cold_dieback", "flood_stress", "shade_young"))  # fmt: skip  # the rules the entry was marked under; drought stays the kept wood's


class Singles(Wood):
    """Kept packed: a row to each stand that has ground, spread over cells and kinds of ground only where others read."""

    def __init__(self, wood, young, stage="hill", pace=None, wet=None, rules=TODAY):
        """wood: the size classes, cleared as wanted. young: weald's "low" or "high" count of young to the seed landed; None for its old flat entry. wet: pine's and birch's growth where water stands 0.1 to 0.3 m down, over their best (weald's wet_slope hard); None for its limits alone."""
        from weald.run import recipe
        from weald.run.runner import make

        self.raw, self.ground, self.seed, self.year, self.taxa, self.ha = wood.raw, wood.ground, wood.seed, 0, wood.taxa, wood.ha
        self.staged, self.heights, self.hidden, self.full, self.liked, self.enter, self.room = wood.staged, wood.heights, wood.hidden, wood.full, wood.liked, wood.enter, wood.room
        entry = dict(establishment="counted_young", entry_cap="none", young_end=young, count_once=True) if young else {}
        self.runner = make(recipe.load("forclim-like"), self.ground, dtype="float32", observe="stand", seed_rain=0.0, chunk=1, dispersal="two_dt",
                           support_m=REACH, disturbance="reset", wet_rule="limits", representation="individuals", patch_m2=PATCH, slots=SLOTS, vigour_sd=0.1, seedling_stage=True, seedling_end=stage,
                           **rules, **entry, **(dict(seedling_pace=pace) if pace else {}), **(dict(wet_slope="hard", wet_slope_guess=wet) if wet else {}))  # fmt: skip
        r, m = self.runner, self.runner.model
        f = r.forcing(range(1))
        frac = np.asarray(f["site_fraction"][0])
        self.lay = r._layout(frac, f)
        with jax.enable_x64(False):
            self._step, self._told = jax.jit(r._scan_compact_impl), jax.jit(self._tell)
            self.state = self._set_down({k: np.asarray(v, float) for k, v in wood.state.items() if k in ("n", "h", "d", "soil")}, frac, m)

    def _set_down(self, old, frac, m):
        at, one = np.asarray(self.lay.idx), m.init_state((1,), jnp.ones((1, m.C)))
        new = {k: np.zeros((len(at), 1, *v.shape[2:]), v.dtype) for k, v in one.items() if k not in ("frac", "soil")}
        new |= {k: np.asarray(self.lay.gather(jnp.asarray(v, one[k].dtype))) for k, v in (("frac", frac), ("soil", old["soil"]))}
        speaks = np.asarray(m.speaks(jnp.asarray(new["frac"])), float)[:, 0]
        rng, free = np.random.default_rng([20261226, self.seed]), np.zeros(len(at), int)
        rows = {k: old[k].reshape(-1, *old[k].shape[3:])[at] for k in ("n", "h", "d")}  # stand, tree, size
        from weald.processes import rates

        for t, k in zip(*np.nonzero(rows["n"].any(0)), strict=True):
            n = rows["n"][:, t, k]
            h, d = ((rows[q][:, t, k] * n).sum() / n.sum() for q in ("h", "d"))
            stems = np.floor(n / np.maximum(speaks, 1e-9) + rng.random(n.shape)).astype(int) * (speaks > 0)
            who = np.repeat(np.arange(len(at)), stems)
            slot = free[who] + np.arange(len(who)) - np.repeat(np.cumsum(stems) - stems, stems)
            if slot.size and slot.max() >= SLOTS:
                raise ValueError("more trees to set down than places")
            new["n"][who, 0, slot], new["h"][who, 0, slot], new["tx"][who, 0, slot] = 1, h, t
            new["d0"][who, 0, slot] = d - float(rates.dbh(jnp.asarray(h), m.params0["h_max"][t]))
            new["vig"][who, 0, slot] = rng.standard_normal(len(who))
            free += stems
        return {k: jnp.asarray(v) for k, v in new.items()}

    def _run(self):
        r, years = self.runner, range(self.year, self.year + 1)
        with jax.enable_x64(False):
            state, (raw, _) = self._step(self.state, r._compact_forcing(r.forcing(years), self.lay), jnp.arange(self.year, self.year + 1), r.params, jnp.uint32(int(self.seed) % 2**32), self.lay)
        return state, np.asarray(raw)

    def _tell(self, state, params):
        """Per cell, tree and size: stems, trunk (cm), height; the floor's light by cell and kind of ground; crown and basal area (m2) by cell and tree; share of the stands with no place left."""
        from weald.processes import rates
        from weald.processes.registry import get

        m, lay, (ny, nx) = self.runner.model, self.lay, self.ground.grid.shape
        h, n, pe, _ = m._elements(state, m.live(params))
        d, area = rates.stem_dbh(h, pe), m.stand_area(state["frac"])
        light = get("light", "layered_beer_lambert").fn(m._tau(state, h, n, pe, area))[1]
        T, K = m.T, len(HEIGHTS) + 1
        at = ((jnp.asarray(lay.cell)[:, None, None] * T + state["tx"]) * K + jnp.searchsorted(jnp.asarray(HEIGHTS, h.dtype), h, side="right")).ravel()
        all_n = n * m.speaks(state["frac"])[..., None]
        add = lambda v: jax.ops.segment_sum(v.ravel(), at, num_segments=ny * nx * T * K).reshape(ny, nx, T, K)  # noqa: E731
        stems = add(all_n)
        mean = lambda v: add(all_n * v) / jnp.maximum(stems, 1e-9)  # noqa: E731
        return dict(stems=stems, d=mean(d), h=mean(h), floor=1 - lay(1 - light), crown=add(all_n * rates.crown_area(h, pe)).sum((2, 3)), basal=add(all_n * jnp.pi / 4 * (d / 100) ** 2).sum(-1), full=(n > 0).all(-1).mean())

    def _now(self):
        with jax.enable_x64(False):
            return {k: np.asarray(v, float) for k, v in self._told(self.state, self.runner.params).items()}

    def seedlings(self):
        m = self.runner.model
        with jax.enable_x64(False):
            return np.asarray(self.lay(self.state["sdl"] * m.speaks(self.state["frac"])[..., None, None]), float).sum(2) / self.ha

    def ground_share(self):
        return np.asarray(self.lay(self.state["frac"]), float)

    def _speaks(self):
        return self.runner.model.speaks(self.state["frac"])[..., None]

    def marked(self, kind):
        with jax.enable_x64(False):
            return np.asarray(self.lay(self.state["sdl"][..., kind, :] * self._speaks()), float)

    def mark(self, kind, many):
        with jax.enable_x64(False):
            here = self.lay.gather(jnp.asarray(many, "f4")) / jnp.maximum(self._speaks(), 1e-9)
            self.state = self.state | {"sdl": self.state["sdl"].at[..., kind, :].set(here)}

    def young(self):
        t = self._now()
        return t["stems"] / self.ha, t["d"], t["h"]

    def shade(self):
        t = self._now()
        return t["floor"], np.minimum(t["crown"] / (self.ha * 1e4 * np.maximum(np.asarray(self.lay(self.state["frac"])).sum(-1), 1e-9)), 1.0)

    def basal(self):
        return self._now()["basal"] / self.ha
