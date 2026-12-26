"""Young birch on a fenced mountain plot at set numbers of sheep: a bench of our sheep and weald's seedlings (docs/predictions.md 151). No deer, no old trees.
scripts/arena.sh scripts/sheep_birch.py run SETTINGS.json SEED [TWIG [STAGE]]     to out/sheep-birch/NAME/SEED-TWIG-STAGE.json, NAME the file's own
uv run python scripts/sheep_birch.py tell NAME
TWIG: how readily sheep take birch beside live grass, 0.5 unless given; STAGE: weald's slow or quick end of seedlings, hill or lowland

SETTINGS: tas, 12 monthly means of the air; pr, 12 of rain, mm; stocks, ewes per km2 by treatment; on, months from 0 with sheep; lambs a ewe; years; before, ewes per km2 in the years before;
start, birch per ha by 0.1 m class of height from 0; seed, birch seed from outside as a share of Rannoch's; count, the years told"""

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / "sheep-birch"
SIDE, CELL, SETTLE = 6, (35, 39), 10  # cells a side; the coldest dry cell of Rannoch, whose soil the plot has: 0.5 m, poor, wet all summer; years of the sheep before
DAYS = np.array([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])


def lay(name, s, seed):
    """The plot as a standing place: every cell the same open slope, its air and rain from the settings."""
    from wights.arena import HOME

    with np.load(HOME / f"rannoch-{seed}-ground.npz") as z:
        old = {k: z[k] for k in z.files}
    head = json.loads(str(old["head"]))
    whole, size = old["land"].shape, (SIDE, SIDE)
    new = {k: np.broadcast_to(v[CELL], (*size, *v.shape[2:])).copy() for k, v in old.items() if v.shape[:2] == whole}
    new["land"][:] = new["dry"][:] = True
    new["width"][:] = 0
    for k in ("trees/n", "trees/slow"):
        new[k][:] = 0
    new["seed_in"] = new["seed_in"] * np.array([s["seed"] * (t == "birch") for t in head["taxa"]])
    tas = np.array(s["tas"], "f4")
    warm = lambda base: (np.maximum(tas - base, 0) * DAYS).sum()  # noqa: E731
    for k, v in dict(tas=tas, pr=np.array(s["pr"], "f4"), t_cold=tas.min(), t_warm=tas.max(), gdd5=warm(5), gdd55=warm(5.5)).items():
        new[f"now/{k}"][:] = v
    place = f"fell-{name}"
    head |= dict(place=place, box=[0, 0, SIDE * head["cell"], SIDE * head["cell"]], wood="none: a bench")
    part = HOME / f".{place}-{seed}-{os.getpid()}.part.npz"
    np.savez_compressed(part, head=json.dumps(head), **{k: v for k, v in new.items() if k != "head"})
    part.rename(HOME / f"{place}-{seed}-ground.npz")
    return place


def plot(s, name, seed, twig, stage):
    """Every treatment from the same start."""
    import jax.numpy as jnp

    from wights.arena import BROWSE, KINDS, Arena
    from wights.flock import graze
    from wights.herd import Herd
    from wights.standin import Supply

    a = Arena(lay(name, s, seed), seed, browsing="low", supply=Supply(thick=1.0), seedlings=stage)
    birch, ha = a.wood.taxa.index("birch"), a.wood.ha
    a.greet()
    a.plants.settled()
    a.herd = Herd(a.plants.land, a.plants.standing(), seed, species=a.body)
    ate = np.zeros(3)  # kg of birch, kg gone short, kg of all

    def year(ewes, living):
        a.living = living

        def flock():
            if ewes and a.herd.month % 12 in s["on"]:
                g = graze(a.herd, ewes, s["lambs"], KINDS, twig)
                a.eaten += g.eaten[..., BROWSE] / a.herd.ha
                ate[:] += g.eaten[..., BROWSE].sum(), g.short, g.eaten.sum()

        july = 0.0
        for m in range(12):
            a.month(None, flock)
            if m == 6:
                july = float(a.herd.standing[..., :2].sum(-1).mean())
        return july

    for _ in range(SETTLE):
        year(s["before"], False)
    plants, wood, month = dict(a.plants.state), dict(a.wood.state), a.herd.month
    start = np.zeros(len(a.wood.heights))
    start[: len(s["start"])] = s["start"]
    lies = a.wood.state["frac"] / a.wood.state["frac"].sum(-1, keepdims=True)
    wood["sdl"] = wood["sdl"].at[..., birch, :].set(jnp.asarray(lies)[..., None] * jnp.asarray(start * ha, "f4"))
    zero, nxt, stand = a.plants.zero, a.plants.next, a.herd.standing.copy()
    out = {}
    for treat, ewes in s["stocks"].items():
        a.plants.state, a.wood.state, a.wood.year, a.plants.zero, a.plants.next = dict(plants), dict(wood), 0, zero, nxt
        a.herd = Herd(a.plants.land, stand, seed, species=a.body)
        a.herd.month = month
        ate[:], rows = 0, []
        for y in range(1, s["years"] + 1):
            july = year(ewes, True)
            small, (stems, _, tall) = a.wood.seedlings()[..., birch, :].mean((0, 1)), a.wood.young()
            rows.append(dict(year=y, seedlings=small.round(3).tolist(), past=float(stems[..., birch, :].sum(-1).mean()), tall=float((stems * tall)[..., birch, :].sum() / max(stems[..., birch, :].sum(), 1e-9)),
                             bitten=float(np.asarray(a.took["browse_lost"])[..., birch].mean()), grass=july))
        out[treat] = dict(ewes=ewes, rows=rows, birch_of_food=float(ate[0] / max(ate[2], 1e-9)), short=float(ate[1] / max(ate[1] + ate[2], 1e-9)))
    return dict(heights=a.wood.heights.tolist(), arms=out)


def run(path, seed, twig=0.5, stage="hill"):
    t0, s, name = time.time(), json.loads(Path(path).read_text()), Path(path).stem
    r = plot(s, name, int(seed), float(twig), stage)
    (OUT / name).mkdir(parents=True, exist_ok=True)
    (OUT / name / f"{seed}-{float(twig):g}-{stage}.json").write_text(json.dumps(r | dict(settings=s)))
    for k, v in r["arms"].items():
        e = v["rows"][-1]
        print(f"{name} {seed} twig {twig} {stage}: {k}: birch per ha {sum(e['seedlings']) + e['past']:.1f}, over 1.3 m {e['past']:.1f}; bitten {np.mean([x['bitten'] for x in v['rows']]):.2f}; July grass {e['grass']:.0f}; birch {v['birch_of_food']:.4f} of their food, short {v['short']:.2f}; {time.time() - t0:.0f} s", flush=True)


def tell(name):
    """By run: birch past seedling, and mean height, each over that without sheep, in the last year."""
    for f in sorted((OUT / name).glob("*.json")):
        r = json.loads(f.read_text())
        h = np.array(r["heights"])
        said = {}
        for k, v in r["arms"].items():
            e = v["rows"][-1]
            n = np.array(e["seedlings"])
            said[k] = (n.sum() + e["past"], (n @ h + e["past"] * e["tall"]) / max(n.sum() + e["past"], 1e-9), v["ewes"])
        none = next(v for v in said.values() if not v[2])
        print(f.stem, "; ".join(f"{k}: number {v[0] / none[0]:.2f}, height {v[1] / none[1]:.2f}" for k, v in said.items()))


if __name__ == "__main__":
    {"run": run, "tell": tell}[sys.argv[1]](*sys.argv[2:])
