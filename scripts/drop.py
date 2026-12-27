"""What each part of the 1 km browsing rule costs and earns: weald's trees on the four shared boxes, one part left out at a time (docs/predictions.md 92).
Run with weald's python, PYTHONPATH=<weald>/src: [BARE=1] drop.py ARM SEED.. | tell"""

import os
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

SIM, RUN50, OUT = Path(os.environ.get("SIM_AT", "../sim")) / "data", Path(os.environ.get("RUN50", "run50.zarr")), Path(__file__).resolve().parents[1] / "out/drop"
BOX = dict(lakes=(327, 517), humber=(480, 428), breckland=(582, 288), rannoch=(253, 759))  # km east of the west side, km north of the top
YEARS, PERIOD, DEER, KM = 300, 10, 5.0, 10  # grown without deer, then the arm for YEARS; the mean of its last 100 is told
START, GROW = 6000, 300
if os.environ.get("BARE"):  # from bare ground, deer from the first year
    START, GROW, OUT = 11000, 0, OUT / "bare"
GL = dict(ground_layer="simple", ground_kinds="ground5", ground_fields=("live", "growth", "cover"))
ARMS = {  # model settings, what is left out
    "none": (GL, ""), "middle": (GL | dict(browse="middle"), ""), "low": (GL | dict(browse="low"), ""), "high": (GL | dict(browse="high"), ""),
    "bramble": (GL | dict(browse="middle", browse_bramble="counted"), ""), "hainich": (GL | dict(browse="middle", browse_choice="hainich"), ""),
    "no_floor": (GL | dict(browse="middle"), "floor"), "no_round": (GL | dict(browse="middle"), "round"), "alike": (GL | dict(browse="middle"), "choice"),
    "share": (GL | dict(browse="middle"), "all"), "bare_none": ({}, ""), "bare_middle": (dict(browse="middle"), ""),
}  # fmt: skip


class Ground:
    """The four boxes one above the other, with deer from year GROW."""

    def __init__(self):
        from weald.ground.landsim import LandsimGround

        self.g = [LandsimGround(SIM / "stores/britain-1km.zarr", SIM / "forcing/britain-1km/delta-hadcm3", RUN50, y0=1240 - n, x0=e + 250, ny=KM, nx=KM) for e, n in BOX.values()]
        a = self.g[0]
        self.classes, self.land = a.classes, np.concatenate([g.grid.land for g in self.g])
        self.grid = replace(a.grid, ny=KM * len(self.g), nx=KM, land=self.land, y0=0, x0=0, NY=KM * len(self.g), NX=KM)
        self.deer, self.round = 0.0, None

    def static(self):
        s = [g.static() for g in self.g]
        return {k: np.concatenate([x[k] for x in s]) for k in s[0]}

    def class_fields(self):
        s = [g.class_fields() for g in self.g]
        return {k: np.concatenate([x[k] for x in s]) for k in s[0]}

    def forcing(self, years):
        y = range(11700 - START + years.start, 11700 - START + years.stop)
        s = [g.forcing(y) for g in self.g]
        f = {k: np.concatenate([x[k] for x in s], 1) for k in s[0]}
        n = (len(years), *self.grid.shape)
        f["deer"] = np.full(n, self.deer, "f4")
        if self.round is not None:
            f["grass_round"] = np.broadcast_to(self.round, n).astype("f4")
        return f

    def accept(self, year, fields):
        pass


def build(arm):
    """weald as its strip runs it, but seed falls everywhere and nothing spreads."""
    from weald.bench.common import runner
    from weald.core import model
    from weald.processes import browse
    from weald.taxa.library import load

    settings, out = ARMS[arm]
    if out == "all":  # one share of what is in reach, everywhere: the middle arm's own, all eaten over all offered
        z = [np.load(f) for f in sorted(OUT.glob("middle_*.npz"))]
        share = sum(x["deer"][x["land"], 0].sum() for x in z) / sum(x["deer"][x["land"], 1].sum() for x in z)
    taken, split = browse.taken, browse.split

    class Rule:  # weald's browse with one part gone
        def __getattr__(self, k):
            return getattr(browse, k)

        @staticmethod
        def taken(deer, on, crowns, floor, grass, grass_round, rule, xp):
            return taken(deer, on, crowns, floor * (out != "floor"), grass, grass if out == "round" else grass_round, rule, xp=xp)

        @staticmethod
        def split(eaten, on, choice, xp):
            if out == "choice":
                return xp.broadcast_to((eaten / xp.maximum(on.sum(-1), 1e-9))[..., None], on.shape)
            if out == "all":
                return xp.broadcast_to(share * (eaten > 0)[..., None], on.shape).astype(on.dtype)
            return split(eaten, on, choice, xp=xp)

    model.browse = Rule()
    g = Ground()
    lib = load("british15").subset(["birch", "pine", "hazel", "oak", "elm", "alder", "lime", "ash", "beech", "willow", "juniper", "aspen", "yew", "holly"])
    r = runner("bins", g, lib=lib, dtype="float32", seed_rain=1.0, chunk=PERIOD, hold=True, n_bins=10, bin_move="share", est_light="score", **settings)
    r.frames = True
    return r, g


def go(arm, seed):
    import jax
    from weald.core.model import RAW
    from weald.run.national import grass_round

    r, g = build(arm)
    st, told, took, t0 = None, [], [], time.perf_counter()
    at = {k: RAW.index(k) for k in ("ba", "ca", "stems", "eaten", "offered", "grass", "bitten")}
    for y in range(0, GROW + YEARS, PERIOD):
        g.deer = DEER if y >= GROW else 0.0
        st, raw, _ = r.run(range(y, y + PERIOD), state=st, seed=seed)
        a = np.asarray(raw)[-1]  # rows, cols, class, tree, reading
        grass = a[..., 0, 0, at["grass"]]
        g.round = np.concatenate([grass_round(grass[i : i + KM], g.land[i : i + KM].astype("f4"), 1000.0) for i in range(0, len(grass), KM)])
        if y >= GROW + YEARS - 100:
            told.append(np.stack([a[..., at[k]].sum(-2) for k in ("ba", "ca", "stems")], -1))
            took.append(np.concatenate([a[..., 0, 0, [at["eaten"], at["offered"], at["grass"]]], a[..., 0, :, at["bitten"]].mean(-1)[..., None], g.round[..., None]], -1))
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / f"{arm}_{seed}.npz", trees=np.mean(told, 0).astype("f4"), deer=np.mean(took, 0).astype("f4"), land=g.land, taxa=np.array(r.model.taxa), s=time.perf_counter() - t0)
    print(arm, seed, round(time.perf_counter() - t0), "s", jax.default_backend(), flush=True)


def tell():
    """Every arm beside `middle`, box by box. mix: half the summed difference in shares of basal area; luck: the farthest two seeds of `middle`."""

    def boxes(arm):
        z = [np.load(f) for f in sorted(OUT.glob(f"{arm}_[0-9].npz"))]
        return np.array([[x["trees"][i * KM : (i + 1) * KM].sum((0, 1)) for i in range(len(BOX))] for x in z]), z  # seed, box, tree, (ba, ca, stems)

    off = lambda a, b: 0.5 * np.abs(a / a.sum(-1, keepdims=True) - b / b.sum(-1, keepdims=True)).sum(-1)  # noqa: E731
    m, z = boxes("middle")
    n = len(m)
    luck = np.array([[off(m[i, b, :, 0], m[j, b, :, 0]) for i in range(n) for j in range(i)] for b in range(len(BOX))]).max(1)
    print("seeds", n, "| luck in the mix", dict(zip(BOX, luck.round(3).tolist())))
    d = np.array([[x["deer"][i * KM : (i + 1) * KM][x["land"][i * KM : (i + 1) * KM]].mean(0) for i in range(len(BOX))] for x in z]).mean(0)
    print("middle: eaten, offered kg per ha, open grass, share bitten, grass round:", *(f"{b} {v.round(3).tolist()}" for b, v in zip(BOX, d)), sep="\n  ")
    lo, hi = boxes("low")[0], boxes("high")[0]
    span = np.array([off(lo[:, b, :, 0], hi[:, b, :, 0]).mean() for b in range(len(BOX))])
    print("low to high, mix:", dict(zip(BOX, span.round(3).tolist())))
    for arm in ARMS:
        if arm == "middle" or not list(OUT.glob(f"{arm}_[0-9].npz")):
            continue
        base = boxes("bare_none")[0] if arm == "bare_middle" else m
        a = boxes(arm)[0]
        for b, name in enumerate(BOX):
            mix = off(a[:, b, :, 0], base[:, b, :, 0])
            ba, stems = (100 * (a[:, b, :, k].sum(-1) / base[:, b, :, k].sum(-1) - 1) for k in (0, 2))
            moved = (a[:, b, :, 0] / a[:, b, :, 0].sum(-1, keepdims=True) - base[:, b, :, 0] / base[:, b, :, 0].sum(-1, keepdims=True)).mean(0)
            top = np.argsort(-np.abs(moved))[:3]
            print(f"{arm:11s} {name:9s} mix {mix.mean():.3f} ({mix.min():.3f} to {mix.max():.3f}){' BEYOND LUCK' if mix.mean() > luck[b] else ''}; ba {ba.mean():+.1f} % ({ba.min():+.1f} to {ba.max():+.1f}); stems {stems.mean():+.1f} % ({stems.min():+.1f} to {stems.max():+.1f});", *(f"{z[0]['taxa'][i]} {moved[i]:+.3f}" for i in top))


if __name__ == "__main__":
    tell() if sys.argv[1] == "tell" else [go(sys.argv[1], int(s)) for s in sys.argv[2:]]
