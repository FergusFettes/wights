"""Standing places, grown woods and settled herds kept warm: arena("rannoch") is a real 10 km square with weald's trees and ground plants and today's deer, ready to live its next month.
Places: lakes, humber, breckland, rannoch, 10 km; arran, the island; breckwide, 30 km about breckland. Made by scripts/arena_ground.py and `python -m wights.arena PLACE SEED`, kept in ~/.cache/wights/arena; one made by other code is refused.
Every year has the place's mean weather and water but for wights' own spread of warmth and growth between years. Which rules grew the trees stands in `head`; needs weald at `head["versions"]["weald"]`."""

import ast
import hashlib
import json
import os
import sys
import time
from dataclasses import replace
from importlib.metadata import distribution
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np

from . import bramble, browse, snow, wealdplants
from .held import hold
from .herd import MONTH_DAYS, Herd, Land
from .reluctance import WATER
from .species import RED_DEER
from .standin import AIR_SD, DIGEST, GROW, LOSS, SHELTER, Supply
from .start import founders
from .wealdplants import WealdPlants

HOME = Path(os.environ.get("WIGHTS_CACHE", "~/.cache/wights")).expanduser() / "arena"
PLACES = ("lakes", "humber", "breckland", "rannoch", "arran", "breckwide")
KINDS = (*wealdplants.KINDS, "browse")
BROWSE = len(KINDS) - 1
DEER = {"low": 2.0, "high": 10.0}  # per km2 of walkable land, each autumn, of the two settled herds
SETTLE = 30  # years, of the ground plants before any deer, and then of each herd
ROUND_M = 3000.0  # how far round water a deer walks sooner than swim
TODAY = dict(breed=1.0, build=0.08, womb_size=0.75)  # today's deer: the working body
REACH = 1500.0  # m that seed falls within, palimpsest's
CROWNS = {"today": {}, "crowded": dict(crowns="crowded", leaf_crown=(("hazel", 16.6),))}  # palimpsest's words for weald's measured crowns
EATERS = {"low": browse.SCOTTISH, "high": browse.HAINICH}
NOVEMBER, DECEMBER = 10, 11
CODE = ("arena", "wealdplants", "standin", "herd", "engine", "species", "held", "start", "browse", "reluctance")


def _code() -> str:
    """The code a settled herd rests on, comments left out."""
    here = Path(__file__).parent
    return hashlib.sha256("".join(ast.unparse(ast.parse((here / f"{n}.py").read_text())) for n in CODE).encode()).hexdigest()


def _under(z, head: str) -> dict:
    """The arrays kept under one name."""
    return {k.removeprefix(head + "/"): z[k] for k in z if k.startswith(head + "/")}


# A weald that lives the older one's woods to the last bit while its new parts are off (scripts/same_wood.py)
SAME = {
    "425a46ace20c67dbc14cc01751d2f89a33ac6358": "9c55802d724333d965b1f9464165d7da566a3346",
    "96f58a4435f9d57483e9a5480bf36eec1cfe7076": "9c55802d724333d965b1f9464165d7da566a3346",  # bracken mended
    "bd574c8c05dbf31925fb9483845f447ff4f55030": "9c55802d724333d965b1f9464165d7da566a3346",  # and pine seedlings slow while small, by pace
    "ffa0d5b5ce711b5843b16b7e5f8af3f15d10be08": "9c55802d724333d965b1f9464165d7da566a3346",  # and entry by the seed that lands, each kind by its own count
    "49e35a4bf32b30dd75d2823d4f45887367a9dd25": "9c55802d724333d965b1f9464165d7da566a3346",  # and the counts whose parents nobody told as guesses
}


class Ground:
    """weald's Ground from a kept place: every year its usual one, with what browsers took of the trees."""

    yearly = False

    def __init__(self, grid, classes, fields):
        self.grid, self.classes, self.now = grid, classes, fields

    def static(self):
        return {}

    def forcing(self, years):
        return {k: np.broadcast_to(v, (len(years), *v.shape)) for k, v in self.now.items()}

    def accept(self, year, fields):
        pass


class Wood:
    """The trees, a year at a time."""

    def __init__(self, z, head, grid, classes, fields, stage=None, pace=None):
        """stage: weald's seedlings, year by year to 1.3 m, at its "hill" or its "lowland" end; None for none. pace: weald's seedling_pace, "hold" or "open"; None for even."""
        from weald.core.model import RAW
        from weald.run import recipe
        from weald.run.runner import make

        self.raw = {k: i for i, k in enumerate(RAW)}
        self.ground, self.seed, self.year = Ground(grid, classes, fields | {"seed_in": z["seed_in"]}), head["seed"], 0
        self.runner = make(recipe.load("forclim-like"), self.ground, dtype="float32", observe="stand", seed_rain=0.0, chunk=1, dispersal="two_dt", support_m=REACH, disturbance="reset",
                           n_bins=10, bin_move="mean", wet_rule="limits", **CROWNS[head["rules"].get("crowns", "today")], **(dict(seedling_stage=True, seedling_end=stage) if stage else {}), **(dict(seedling_pace=pace) if pace else {}))
        cfg = {k: str(getattr(self.runner.model.cfg, k, None)) for k in head["rules"]}
        if odd := {k: (v, cfg[k]) for k, v in head["rules"].items() if cfg[k] != v}:
            raise ValueError(f"weald here has other rules than grew this wood: {odd}")
        self.taxa, self.ha = list(self.runner.lib.names), grid.cell_m**2 / 1e4
        self.state = {k: jnp.asarray(v) for k, v in _under(z, "trees").items()}
        self.staged = np.zeros(len(self.taxa), bool)
        if stage:
            from weald.processes import rates

            self.staged, edges = np.array([t in rates.SEEDLING_YEARS for t in self.taxa]), np.array(rates.SEEDLING_EDGES)
            self.heights, self.hidden = (edges[1:] + edges[:-1]) / 2, 0.0  # hidden: m, under which no deer finds a seedling
            self.full = None  # m, over which a seedling is found as readily as a tree, less in step with its height below; None: all alike
            self.liked = np.ones(len(self.taxa))  # by tree, how readily it is taken, seedlings and stems, beside what `choice` says of its kind; under 1 the mouth is offered less too
            self.room = None  # share of the year's new trees let in by cell, None for all: 0 where none can stand
            self.enter = np.ones(len(self.taxa))  # by tree, share of the year's new seedlings let in: 0 to follow marked ones alone
            self.state["sdl"] = jnp.zeros((*grid.shape, len(classes), len(self.taxa), len(self.heights)), "f4")

    def seedlings(self):
        """Seedlings per ha of cell by tree and height class, where weald grows them by the year; else None."""
        return np.asarray(self.state["sdl"], float).sum(2) / self.ha if self.staged.any() else None

    def ground_share(self):
        """Share of each cell by kind of ground."""
        return np.asarray(self.state["frac"], float)

    def marked(self, kind):
        """One tree's seedlings by cell, kind of ground and height class, in all."""
        return np.asarray(self.state["sdl"], float)[..., kind, :]

    def mark(self, kind, many):
        """Sets that tree's seedlings, as marked() tells them."""
        self.state = self.state | {"sdl": self.state["sdl"].at[..., kind, :].set(jnp.asarray(many, "f4"))}

    def seen(self):
        """How readily each tree's seedlings are found and taken, by height."""
        return self.liked[:, None] * (self.heights > self.hidden) * (browse.found(self.heights, self.full) if self.full else 1.0)

    def live(self, took, seedlings=None, let=None):
        """One year; took: browse.effect(), by cell and tree; seedlings: share bitten by cell, tree and height, where they are not all bitten alike; let: share of the year's new trees the ground plants let in, by cell and kind of ground (weald's gl_est). Returns the young that came through, per ha of cell by tree."""
        each = (*self.ground.grid.shape, len(self.ground.classes), len(self.taxa))
        self.ground.now |= {k: np.broadcast_to(v[:, :, None], each).astype("f4") for k, v in took.items()}
        if self.staged.any():  # those held back by the year are not thinned again on the way in
            self.ground.now["est_scale"] = np.where(self.staged, self.enter, self.ground.now["est_scale"]).astype("f4")
            by = (*each, len(self.heights))
            seen = (self.heights > self.hidden).astype("f4")
            self.ground.now |= {to: np.broadcast_to(self.ground.now[of][..., None] * seen, by) for to, of in (("seedling_bitten", "browse_lost"), ("seedling_killed", "browsed"))}
            if seedlings is not None:
                self.ground.now |= {to: np.broadcast_to((part * seedlings)[:, :, None], by).astype("f4") for to, part in (("seedling_bitten", 1.0), ("seedling_killed", browse.KILL))}
        if self.staged.any() and self.room is not None:
            self.ground.now["est_scale"] = (self.ground.now["est_scale"] * self.room[:, :, None, None]).astype("f4")
        if let is not None:
            self.ground.now["est_scale"] = (self.ground.now["est_scale"] * let[..., None]).astype("f4")
        self.state, raw = self._run()
        self.year += 1
        return np.asarray(raw[0][..., self.raw["recruits"]].sum(2, dtype=float)) / self.ha

    def _run(self):
        return self.runner.run(range(self.year, self.year + 1), seed=self.seed, state=self.state)[:2]

    def _stems(self):
        m = self.runner.model
        with jax.enable_x64(False):
            h, n, pe, _ = m._elements(self.state, m.live(self.runner.params))
        return h, n, pe

    def young(self):
        """Stems per ha of cell, trunk and height, by tree and size."""
        h, n, d = (np.asarray(v, float) for v in (*self._stems()[:2], self.state["d"]))
        stems, d = n.sum(2), np.broadcast_to(d, n.shape)
        mean = lambda v: np.where(stems > 0, (n * v).sum(2) / np.maximum(stems, 1e-12), v.mean(2))  # noqa: E731
        return stems / self.ha, mean(d), mean(h)

    def shade(self):
        """Share of light on the floor of each kind of ground, and of each cell under crowns."""
        from weald.processes.registry import get

        m, (h, n, pe) = self.runner.model, self._stems()
        with jax.enable_x64(False):
            area = self.state["frac"] * m.cell_area
            floor = get("light", "layered_beer_lambert").fn(m._tau(self.state, h, n, pe, area))[1]
            raw, area = m.observe(self.state, self.runner.params, (none := jnp.zeros((*area.shape, m.T))), {"deaths": none}, area)
        crowns = np.asarray(raw, float)[..., self.raw["ca"]].sum((2, 3)) / np.maximum(np.asarray(area, float).sum(-1), 1e-9)
        return np.asarray(floor, float), np.minimum(crowns, 1.0)

    def basal(self):
        """m2 per ha of cell, by tree."""
        h, n, d = (np.asarray(v, float) for v in (*self._stems()[:2], self.state["d"]))
        return (n * np.pi / 4 * (np.broadcast_to(d, n.shape) / 100) ** 2).sum((2, 4)) / self.ha


class Plants(WealdPlants):
    """weald's ground plants under a real place's trees, and the young trees a deer can reach, as the fifth food."""

    def __init__(self, z, head, grid, classes, fields, seed, supply):
        from weald.run import recipe
        from weald.run.runner import make

        self.p, self.seed, self.weather, self.settle, self.start, self.next, self.place = supply, seed, None, SETTLE, 0, None, 1.0
        self.frac, self.tas = fields["site_fraction"].astype(float), fields["tas"].astype(float)
        dry = z["dry"]
        self.mean_air = self.tas[dry].mean(0)
        self.land = Land(head["cell"], np.zeros(dry.shape), dry, wet=z["width"], water=WATER._replace(round_m=ROUND_M))
        w = np.array([c.wetness for c in classes])
        tree = np.array([not c.treeless for c in classes])
        b, of = np.clip(fields["base_status"], 0, 1), self.frac * tree
        self.open = np.stack([(of * v).sum(-1) for v in ((1 - w) * b, (1 - w) * (1 - b), w)], -1)
        self.plants = make(recipe.load("forclim-like"), Ground(grid, classes, fields), seed_rain=0.0, dispersal="two_dt", support_m=REACH, disturbance="reset", n_bins=10, bin_move="mean",
                           wet_rule="limits", ground_layer="simple", ground_step="months", ground_fields=("live", "growth", "cover"), **({"ground_kinds": "ground5"} if supply.bramble else {}))
        names = list(self.plants.model.gl_names)
        self.shrub, self.k = names.index("dwarf_shrub"), [names.index(n) for n in ("grass", "dwarf_shrub", "bracken", "wet_grass")]
        self.rain, self.pack = fields["pr"].astype(float), np.zeros(dry.shape)
        self.names = KINDS
        if supply.bramble:
            self.names, self.thicket, self.thorn = (*KINDS, "bramble"), bramble.Thicket(), names.index("bramble")
        self.state = self.plants.init_state(0) | {"frac": jnp.asarray(self.frac)}
        s, self.stood_twig = 0.0, {}
        for t in range(72):
            self.stood_twig[t % 12] = s
            s = (s + GROW[t % 12]) * (1 - LOSS[3, t % 12])

    def lay(self, floor, crowns, offer):
        """The light and shelter of the trees, and kg per ha of cell a year of theirs within reach."""
        c = crowns[..., None]
        self.state = self.state | {"gl_floor": jnp.asarray(floor)}
        self.land.shelter, self.offer = np.concatenate([self.open * (1 - c), self.open.sum(-1, keepdims=True) * c], -1) @ SHELTER, offer

    def settled(self):
        for t in range(12 * self.settle):
            self._month(t, self.mean_air[t % 12])

    def air(self, month):
        return self.mean_air[month % 12] + self.p.vary_air * AIR_SD[month % 12] * np.random.default_rng([self.seed, 3, month]).standard_normal()

    def much(self, y):
        return self.year(y)

    frozen = None  # by cell and class, 1 where bracken stands and shall stay; None: weald's own, which spreads and never leaves (docs/predictions.md 148)

    barred = None  # cells where bracken never stands

    def bar_bracken(self, cells):
        """From now on no bracken stands on `cells`, whatever weald's rule lets in."""
        self.barred = list(self.plants.model.gl_names).index("bracken"), jnp.asarray(~cells[..., None], "f4")

    def freeze_bracken(self, never=None):
        """From now on bracken stays where it is, and goes from the cells `never`."""
        b = list(self.plants.model.gl_names).index("bracken")
        self.frozen = b, self.state["gl_here"][..., b] * (1.0 if never is None else jnp.asarray(~never[..., None], "f4"))

    def _month(self, t, air, much=1.0):
        if self.frozen:
            b, here = self.frozen
            self.state = self.state | {"gl_here": self.state["gl_here"].at[..., b].set(here)} | {k: self.state[k].at[..., b].multiply(here > 0) for k in ("gl_live", "gl_dead", "gl_ref")}
        if self.barred:
            b, may = self.barred
            self.state = self.state | {k: self.state[k].at[..., b].multiply(may) for k in ("gl_here", "gl_live", "gl_dead", "gl_ref")}
        y, m = divmod(t, 12)
        self.state, table = self.plants.ground_month(self.state, m, y, seed=self.seed, tas_m=self.tas[..., m] + air - self.mean_air[m], much=much)
        return table

    def standing(self, month=0):
        s = np.concatenate([super().standing(month), (self.offer * self.stood_twig[month % 12])[..., None]], -1)
        return np.concatenate([s, self.thicket.standing(self._held()[0][..., self.thorn])[..., None]], -1) if self.thicket else s

    def food(self, month, stock):
        if self.thicket:
            self.leaf_left = stock[..., BROWSE + 1]
        f, m = super().food(month, stock[..., :BROWSE]), month % 12
        add = lambda v, x: np.concatenate([v, np.broadcast_to(np.asarray(x, float)[..., None], (*self.land.shape, 1))], -1)  # noqa: E731
        near = self.tas[..., m] - self.mean_air[m]
        if self.p.snow:
            self.pack, lies = snow.month(self.pack, self.air(month) + near, self.rain[..., m], MONTH_DAYS[m], np.random.default_rng([self.seed, 14, month]))
            f = replace(f, snow=lies)
        if self.p.by_place:
            f = replace(f, air=f.air + near)
        f = replace(f, names=KINDS, growth=add(f.growth, self.offer * GROW[m]), loss=add(f.loss, LOSS[3, m]), digest=add(f.digest, DIGEST[3, m]), into=np.append(f.into, -1), gut=np.append(f.gut, 0.9),
                       over=f.over if np.ndim(f.over) == 0 else add(f.over, 1.0), twig=BROWSE)
        if not self.thicket:
            return f
        grown, loss, dig = self.thorns
        return replace(f, names=self.names, growth=add(f.growth, grown), loss=add(f.loss, loss), digest=add(f.digest, dig), into=np.append(f.into, -1), gut=np.append(f.gut, bramble.GUT),
                       over=f.over if np.ndim(f.over) == 0 else add(f.over, 1.0), bramble=BROWSE + 1, ready=bramble.ready(m))


class Arena:
    """A place, its wood, its plants and a herd. `year()` or `month()` live them together; or take `plants` and `herd` and write the loop yourself, with the wood standing still."""

    def __init__(self, place, seed=1, browsing="low", wood=True, supply=None, body=None, seedlings=None, holds=True):
        """browsing: which of the two studies says what deer pick among young trees. wood: False holds the trees as they stand, so nothing the deer do reaches them. holds: False lets seedlings in as if nothing grew on the ground beside them."""
        # seedlings: None, or weald's stage at its "hill" or "lowland" end, or that and pine's pace by height, ("hill", "hold") or ("hill", "open")
        from weald.ground.contract import Grid, SiteClass

        path = HOME / f"{place}-{seed}-ground.npz"
        if not path.exists():
            raise FileNotFoundError(f"{path}: make it with palimpsest's Python and scripts/arena_ground.py {place} {seed}")
        self.made = hashlib.sha256(path.read_bytes()).hexdigest()
        z = np.load(path)
        self.head = head = json.loads(str(z["head"]))
        have = json.loads(distribution("weald").read_text("direct_url.json") or "{}").get("vcs_info", {}).get("commit_id", "unknown")
        if have != head["versions"]["weald"] and SAME.get(have) != head["versions"]["weald"]:
            raise ValueError(f"{place} was grown by weald {head['versions']['weald']} and this is {have}: run with that one, or grow the place again")
        self.name, self.seed, self.browsing, self.living, self.holds = place, seed, browsing, wood, holds
        fields = _under(z, "now")
        grid, classes = Grid(*z["land"].shape, head["cell"], land=z["land"]), tuple(SiteClass(**c) for c in head["classes"])
        self.wood = Wood(z, head, grid, classes, dict(fields), *(seedlings if isinstance(seedlings, tuple) else (seedlings,)))
        self.plants = Plants(z, head, grid, classes, dict(fields), seed, replace(supply or Supply(), chill=0.0))
        self.dry, self.km2 = z["dry"], float(z["dry"].sum()) * head["cell"] ** 2 / 1e6
        self.choice = np.array([EATERS[browsing][t] for t in self.wood.taxa])
        self.body = RED_DEER._replace(**(TODAY | (body or {})))
        n = (*z["land"].shape, len(self.wood.taxa))
        self.came, self.let, self.took, self.eaten = np.zeros(n), np.full(n, browse.SEEDLING_YEARS), browse.effect(np.zeros(n)), np.zeros(n[:2])
        self.herd, self.culled = None, 0

    def greet(self):
        """The first of January: what the trees shade and offer this year."""
        seedlings = browse.SEEDLING_YEARS * self.came / np.maximum(self.let, 1e-12)
        self.stems = self.wood.young()
        self.offer = browse.offer(*self.stems, np.where(self.wood.staged, 0.0, seedlings)) * (self.wood.liked if self.wood.staged.any() else 1.0)
        if self.wood.staged.any():
            self.offer = self.offer + browse.seedlings_offer(self.wood.seedlings() * self.wood.seen(), self.wood.heights)
        self.plants.lay(*self.wood.shade(), self.offer.sum(-1))
        self.eaten = np.zeros(self.dry.shape)

    def part(self):
        """The last of December: the trees live the year they were bitten in."""
        if self.living:
            keep, by_height = 1 - 1 / browse.SEEDLING_YEARS, bool(self.wood.staged.any() and (self.wood.full or (self.wood.liked != 1).any()))
            self.took = browse.effect(browse.split(self.eaten, self.offer, self.choice)) if not by_height else self._by_height()
            self.came, self.let = keep * self.came + self.wood.live(self.took, self.bitten if by_height else None, np.asarray(self.plants.state["gl_est"], float) if self.holds else None), keep * self.let + self.took["est_scale"]

    def _by_height(self):
        """What was eaten, shared out among trees and each height of seedling: those hard to find are bitten less for the same mouths."""
        s, h = self.wood.seedlings(), self.wood.heights
        n, tall = s.shape[2], len(h)
        young = browse.BITE * browse.SEEDLING_LEAF * s * (h / 0.5) ** browse.SEEDLING_POWER
        trees = browse.offer(*self.stems, 0.0)
        choice = np.concatenate([np.maximum(self.choice * self.wood.liked, 1e-3), np.maximum(self.choice[:, None] * self.wood.seen(), 1e-3).ravel()])
        bitten = browse.split(self.eaten, np.concatenate([trees, young.reshape(*s.shape[:2], n * tall)], -1), choice)
        self.bitten = bitten[..., n:].reshape(*s.shape[:2], n, tall)
        return browse.effect(bitten[..., :n])

    def month(self, held=None, first=None):
        """One month: held is the most deer per km2 left each autumn, None for none taken. first: called before the deer feed, as Wolves.month."""
        h, m = self.herd, self.herd.month % 12
        if m == 0:
            self.greet()
        if m == NOVEMBER and held is not None:
            self.culled += len(hold(h, held))
        if first:
            first()
        out = h.step(self.plants.food(h.month, h.standing))
        self.eaten += out.eaten[..., BROWSE] / h.ha
        if m == DECEMBER:
            self.part()
        return out

    def year(self, held=None, first=None) -> dict:
        """Twelve months from January, told in a row: deer per km2 at the end of October and of the year, born, died and taken per km2, the leanest month's fat in %, kg per ha a year of young trees offered and eaten,
        and stems per ha of land by height and kind."""
        if self.herd.month % 12:
            raise ValueError("a year begins in January")
        born = died = 0
        fat, october, taken = [], 0, self.culled
        for m in range(12):
            if m == NOVEMBER:
                october = self.herd.n
            out = self.month(held, first)
            born, died = born + out.births, died + len(out.deaths)
            fat.append(100 * float(self.herd.fat_share.mean()) if self.herd.n else np.nan)
        stems, _, tall = self.stems
        band = lambda a, b: np.where((tall >= a) & (tall < b), stems, 0).sum(-1)[self.dry].mean(0)  # noqa: E731
        return dict(october=october / self.km2, deer=self.herd.n / self.km2, born=born / self.km2, died=died / self.km2, taken=(self.culled - taken) / self.km2, fat=min(fat), offer=float(self.offer.sum(-1)[self.dry].mean()),
                    eaten=float(self.eaten[self.dry].mean()), young=band(0, 3), poles=band(3, 10), basal=self.wood.basal()[self.dry].mean(0))

    # ---- keeping

    def state(self) -> dict:
        p = self.plants
        out = {f"herd/{k}": np.asarray(v) for k, v in self.herd.state().items()} | {f"plants/{k}": np.asarray(v) for k, v in p.state.items()} | {f"wood/{k}": np.asarray(v) for k, v in self.wood.state.items()}
        return out | {f"took/{k}": v for k, v in self.took.items()} | {"came": self.came, "let": self.let, "eaten": self.eaten, "at": np.array([p.next, p.zero, self.wood.year, self.culled])}

    def load(self, state):
        """Go on from `state()`, taken at the end of a year."""
        self.plants.state = {k: jnp.asarray(v) for k, v in _under(state, "plants").items()}
        self.wood.state = {k: jnp.asarray(v) for k, v in _under(state, "wood").items()}
        self.took, self.came, self.let, self.eaten = _under(state, "took"), *(np.array(state[k]) for k in ("came", "let", "eaten"))
        self.plants.next, self.plants.zero, self.wood.year, self.culled = (int(v) for v in state["at"])
        self.greet()
        self.herd = Herd(self.plants.land, np.zeros((*self.dry.shape, len(KINDS))), self.seed, species=self.body)
        self.herd.load(_under(state, "herd"))


def arena(place, deer="high", seed=1, **more) -> Arena:
    """A kept place with its settled herd: deer "low" or "high", see DEER. more: Arena's own."""
    a, path = Arena(place, seed, **more), HOME / f"{place}-{seed}-{deer}.npz"
    if not path.exists():
        raise FileNotFoundError(f"{path}: make it with python -m wights.arena {place} {seed}")
    with np.load(path) as z:
        if str(z["code"]) != _code() or str(z["made"]) != a.made:
            raise ValueError(f"{path.name} was made by other code or on another wood: make it again with python -m wights.arena {place} {seed}")
        kept = {k: z[k] for k in z.files if k not in ("code", "made")}
    if a.plants.thicket:  # the herd was settled without it: the plants have their years again with it, before the herd comes
        fresh = a.plants.state
        a.load(kept)
        a.plants.state = fresh
        a.greet()
        a.plants.settled()
        a.herd.put_stock(a.plants.standing(a.herd.month))
        a.herd.food_book = np.zeros((3, len(a.plants.names)), np.int64)
    else:
        a.load(kept)
    a.culled = 0
    return a


def make(place, seed=1):
    """Settle the plants, count the young that come through where nothing bites, and settle the two herds, the high one grown up from the low, with the trees standing still."""
    t0 = time.time()
    a = Arena(place, seed, wood=False)
    kept = a.wood.state, a.wood.year
    for _ in range(SETTLE // 3):
        a.came = a.came + a.wood.live(a.took) * browse.SEEDLING_YEARS / (SETTLE // 3)
    a.wood.state, a.wood.year = kept
    a.greet()
    a.plants.settled()
    print(f"{place} {seed}: plants settled, {time.time() - t0:.0f} s, offer {a.offer.sum(-1)[a.dry].mean():.1f} kg/ha, standing {np.round(a.plants.standing()[a.dry].mean(0))}", flush=True)
    a.herd = Herd(a.plants.land, a.plants.standing(), seed, species=a.body)
    founders(a.herd, round(1.3 * DEER["low"] * a.km2), seed=seed)
    for name, held in DEER.items():
        rows = [a.year(held) for _ in range(SETTLE)]
        path = HOME / f"{place}-{seed}-{name}.npz"
        part = path.with_name(f".{path.name}")
        np.savez_compressed(part, code=_code(), made=a.made, **a.state())
        part.rename(path)
        print(f"{place} {seed} {name}: October " + " ".join(f"{r['october']:.1f}" for r in rows[::3]) + f"; eaten {rows[-1]['eaten']:.2f} of {rows[-1]['offer']:.1f} kg/ha, fat {rows[-1]['fat']:.1f} %, {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    make(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1)
