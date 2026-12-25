"""Young trees on open hill under red deer and sheep, Rannoch and the Lakes (docs/predictions.md 128). The ground is wold's; that it is open is assumed: the kept wild wood is cleared but for scattered pieces.
scripts/arena.sh scripts/open_hill.py grass PLACE SEED             how thick the grass stands, before any mouth
scripts/arena.sh scripts/open_hill.py run PLACE SEED PICKS [YEARS] to out/hill/PLACE-SEED-PICKS.json; PICKS low or high, which study says what is picked among young trees
uv run python scripts/open_hill.py tell"""

import itertools
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / "hill"
WOOD = 0.10  # share of the dry land still under its old trees, whole cells of the warmer half by lot; assumed. Seed from outside is cut to the same share
MEASURED = 701.0  # kg dry per ha: the thinnest grass on which red deer hinds' eating was measured (Heydon 1993)
DEER = (0, 5, 10, 20)  # per km2 left each autumn
SHEEP = {"none": (0, 0.0), "20": (20, 0.0), "20 twig": (20, 1.0), "50": (50, 0.0), "50 twig": (50, 1.0), "150": (150, 0.0), "150 twig": (150, 1.0)}  # ewes per km2 all year, each with a lamb from May to September; and whether they take twig as readily as live grass
WARM, OCTOBER, MARCH, BROWSE = 10, 9, 2, 4


def open_hill(place, seed, picks):
    from wights.arena import Arena
    from wights.standin import Supply

    a = Arena(place, seed, browsing=picks, supply=Supply(thick=1.0))
    warm = a.plants.tas.mean(-1)
    low = a.dry & (warm >= np.median(warm[a.dry]))
    kept = np.zeros(a.dry.shape, bool)
    kept.flat[np.random.default_rng([seed, 8]).choice(np.flatnonzero(low), round(WOOD * a.dry.sum()), replace=False)] = True
    s = a.wood.state
    gone = lambda v: v * kept.reshape(kept.shape + (1,) * (v.ndim - 2)).astype(v.dtype)  # noqa: E731
    a.wood.state = s | {k: gone(s[k]) for k in ("n", "slow")}
    a.wood.ground.now["seed_in"] = a.wood.ground.now["seed_in"] * WOOD
    a.greet()
    a.plants.settled()
    return a, a.dry & ~kept


def swards(a, where):
    """kg per ha of ground, all grass live and dead, by cell and kind of ground; and hectares of each."""
    p, (g, _, _, w) = a.plants, a.plants.k
    kg = sum(np.asarray(p.state[n], float)[..., k] for n in ("gl_live", "gl_dead") for k in (g, w))
    return kg, p.frac * where[..., None] * a.herd.ha if a.herd else p.frac * where[..., None] * a.wood.ha


def thin(a, where):
    """Share of the grass, by weight, that stands thinner than was ever measured."""
    kg, ha = swards(a, where)
    return float((kg * ha * (kg < MEASURED)).sum() / max((kg * ha).sum(), 1e-9))


def tall(a, where, over=2.0):
    """Stems per ha of open land past a height, by tree."""
    stems, _, h = a.wood.young()
    return np.where(h >= over, stems, 0).sum(-1)[where].mean(0)


def grass(place, seed):
    a, where = open_hill(place, int(seed), "low")
    kg, ha = swards(a, where)
    names = [c["name"] for c in a.head["classes"]]
    print(f"{place} {seed}: January; {where.sum()} open cells; thinner than {MEASURED:.0f}: {thin(a, where):.2f} of the grass")
    for t in range(12 * a.plants.settle, 12 * a.plants.settle + 12):
        a.plants._month(t, a.plants.mean_air[t % 12])
        if t % 12 in (MARCH, OCTOBER):
            kg, ha = swards(a, where)
            print(f"  end of month {t % 12 + 1}: thinner {thin(a, where):.2f} by weight, {(ha * (kg < MEASURED)).sum() / ha.sum():.2f} by ground; by ground " + ", ".join(f"{n} {(kg * ha)[..., i].sum() / max(ha[..., i].sum(), 1e-9):.0f} ({ha[..., i].sum() / ha.sum():.2f})" for i, n in enumerate(names)), flush=True)


def one(a, where, start, deer, ewes, twig, years):
    from wights.arena import KINDS
    from wights.flock import graze
    from wights.herd import Herd
    from wights.start import founders

    a.wood.state, a.plants.state = dict(start[0]), dict(start[1])
    a.wood.year, a.plants.next, a.culled = 0, None, 0
    n = (*a.dry.shape, len(a.wood.taxa))
    from wights import browse

    a.came, a.let, a.took = np.zeros(n), np.full(n, browse.SEEDLING_YEARS), browse.effect(np.zeros(n))
    a.greet()
    a.herd = h = Herd(a.plants.land, a.plants.standing(), a.seed, species=a.body)
    if deer:
        founders(h, round(1.2 * deer * a.km2), seed=a.seed)
    sheep = [0.0, 0.0, 0.0]  # kg of twig, kg gone short, kg of all

    def flock():
        if ewes:
            g = graze(h, ewes, names=KINDS, twig=twig)
            a.eaten += g.eaten[..., BROWSE] / h.ha
            for i, v in enumerate((g.eaten[..., BROWSE].sum(), g.short, g.eaten.sum())):
                sheep[i] += v

    rows, thinness, twigs, offers, dead = [], [], [], [], []
    for y in range(WARM + years):
        a.living = y >= WARM  # ten years for deer and grass to come to terms, the trees standing still
        if y == WARM:
            sheep[:] = [0.0] * 3
        october = died = 0
        for m in range(12):
            if m == 10:
                october = h.n / a.km2
            died += len(a.month(deer, flock).deaths)
            if m == OCTOBER and a.living:
                thinness.append(thin(a, where))
        if a.living:
            twigs.append(float(a.eaten[where].mean())), offers.append(float(a.offer.sum(-1)[where].mean())), dead.append(died / max(october * a.km2, 1))
            if (y - WARM + 1) % 10 == 0:
                rows.append(dict(year=y - WARM + 1, tall=tall(a, where).round(3).tolist(), small=float(tall(a, where, 0).sum() - tall(a, where).sum()), deer=october))
    late = slice(years // 2, None)
    return dict(rows=rows, thin=float(np.mean(thinness[late])), twig=float(np.mean(twigs[late])), offer=float(np.mean(offers[late])), dead=float(np.mean(dead)), sheep_twig=sheep[0], sheep_short=sheep[1] / max(sheep[1] + sheep[2], 1e-9))


def run(place, seed, picks, years=50):
    OUT.mkdir(parents=True, exist_ok=True)
    t0, out = time.time(), {}
    a, where = open_hill(place, int(seed), picks)
    start = dict(a.wood.state), dict(a.plants.state)
    out = dict(taxa=a.wood.taxa, versions=a.head["versions"], open=int(where.sum()), runs={})
    for deer, (name, (ewes, twig)) in itertools.product(DEER, SHEEP.items()):
        r = out["runs"][f"{deer} {name}"] = one(a, where, start, deer, ewes, twig, int(years))
        z = r["rows"][-1]
        print(f"{place} {seed} {picks}: deer {deer}, sheep {name}: {sum(z['tall']):.1f} per ha past 2 m, {z['small']:.0f} under, deer {z['deer']:.1f}, dead {100 * r['dead']:.0f} %, twig {r['twig']:.2f} of {r['offer']:.2f}, thin {r['thin']:.2f}, sheep short {r['sheep_short']:.2f}, {time.time() - t0:.0f} s", flush=True)
    (OUT / f"{place}-{seed}-{picks}.json").write_text(json.dumps(out))


def tell():
    for place, picks in itertools.product(("rannoch", "lakes"), ("low", "high")):
        runs = [json.loads(p.read_text()) for p in sorted(OUT.glob(f"{place}-[0-9]-{picks}.json"))]
        if not runs:
            continue
        print(f"\n**{place}, {picks} picks, {len(runs)} seeds**: stems per ha of open land past 2 m after 50 years (range); deer that truly stood; share of the grass thinner than measured\n\n| deer held | " + " | ".join(f"sheep {n}" for n in SHEEP) + " |\n" + "|---" * (len(SHEEP) + 1) + "|")
        for deer in DEER:
            cells = []
            for n in SHEEP:
                r = [x["runs"][f"{deer} {n}"] for x in runs]
                t = [sum(x["rows"][-1]["tall"]) for x in r]
                cells.append(f"{np.mean(t):.0f} ({min(t):.0f} to {max(t):.0f}); {np.mean([x['rows'][-1]['deer'] for x in r]):.1f}; {np.mean([x['thin'] for x in r]):.2f}")
            print(f"| {deer} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    {"grass": grass, "run": run, "tell": tell}[sys.argv[1]](*sys.argv[2:])
