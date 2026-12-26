"""Young trees in the woods of a real Highland place at its counted deer (docs/predictions.md 140). Needs its ground (scripts/arena_ground.py), its cover and out/real/places.json (scripts/real_places.py).
python scripts/real_woods.py run PLACE SEED PICKS [YEARS]     to out/real/runs/PLACE-SEED-PICKS.json: with no mouths (low alone), with the deer counted, and with the ewes of its parishes beside them (out/real/sheep.json, scripts/sheep_density.py)"""

import json
import os
import sys
import time

import numpy as np

os.environ["COVER"] = "today"
import open_hill
from hefts import SMALL, Clumps

OUT = open_hill.OUT.parent / "real"
SHEEP = {"even": ("middle", 0.5, False), "hefts": ("middle", 0.5, True), "full": ("middle", 1.0, False), "many": ("lochaber", 1.0, False)}  # ewes over those of 2023, how readily twig is taken beside live grass, and whether clumps keep to 19 ha
PACE = 12.0  # years from seed to 1.3 m where nothing bites, by orch 26 December, till weald grows seedlings by the year
WARM, THICK = 10, 7.0  # years with the trees still; cm, where the survey's young trees end


def one(a, start, weight, deer, years, ewes=0.0, twig=0.0, where=None):
    from wights import browse

    browse.SEEDLING_YEARS = PACE  # read anew at every use
    from wights.arena import KINDS
    from wights.flock import graze
    from wights.herd import Herd
    from wights.start import founders

    a.wood.state, a.plants.state = dict(start[0]), dict(start[1])
    a.wood.year, a.plants.next, a.culled = 0, None, 0
    n = (*a.dry.shape, len(a.wood.taxa))
    a.came, a.let, a.took = np.zeros(n), np.full(n, browse.SEEDLING_YEARS), browse.effect(np.zeros(n))
    a.greet()
    a.herd = h = Herd(a.plants.land, a.plants.standing(), a.seed, species=a.body)
    if deer:
        founders(h, round(1.2 * deer * a.km2), seed=a.seed)
    mean = lambda v: (np.asarray(v, float) * weight.reshape(weight.shape + (1,) * (np.ndim(v) - 2))).sum((0, 1)) / weight.sum()  # noqa: E731

    def young():
        stems, d, _ = a.wood.young()
        return mean(np.where(d < THICK, stems, 0).sum(-1)).round(3).tolist()

    short = [0.0, 0.0]

    def flock():
        g = graze(h, ewes(h) if callable(ewes) else ewes, names=KINDS, twig=twig)
        a.eaten += g.eaten[..., open_hill.BROWSE] / h.ha
        short[0], short[1] = short[0] + g.short, short[1] + g.eaten.sum()

    rows, stood, bitten, thin = [dict(year=0, young=young())], [], [], []
    for y in range(WARM + years):
        a.living = y >= WARM
        for m in range(12):
            if m == 11:
                stood.append(h.n / a.km2)  # after the season's shooting
            a.month(deer, flock if ewes else None)
            if m == open_hill.OCTOBER and a.living:
                thin.append(open_hill.thin(a, where))
            if m == 0:
                offer = a.offer.copy()
        if a.living:
            bitten.append(float(mean(a.took["browse_lost"] * offer).sum() / max(mean(offer).sum(), 1e-9)))
            if (y - WARM + 1) % 10 == 0:
                rows.append(dict(year=y - WARM + 1, young=young()))
    return dict(rows=rows, stood=float(np.mean(stood[-years:])), bitten=float(np.mean(bitten[-10:])), thin=float(np.mean(thin[-10:])), short=short[0] / max(sum(short), 1e-9))


def run(place, seed, picks, years=30):
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    t0, deer = time.time(), json.loads((OUT / "places.json").read_text())[place]["deer"]
    a, where = open_hill.open_hill(place, int(seed), picks)
    known = json.loads((OUT / "sheep.json").read_text())
    ewes, back = known["places"][place]["ewes"], known["back"] | {"middle": sum(known["back"].values()) / 2}
    with np.load(open_hill.HIGHLAND / f"{place}.npz") as z:
        weight = z["native"] * a.woods
    if weight.sum() < 1:  # under 6 ha of native wood on its wooded cells
        weight = a.woods.astype(float)
    start, runs = (dict(a.wood.state), dict(a.plants.state)), {}
    arms = ({"none": (0.0, 0.0, 0.0, False)} if picks == "low" else {}) | {"counted": (deer, 0.0, 0.0, False)} | {k: (deer, ewes * back[times], twig, kept) for k, (times, twig, kept) in SHEEP.items() if picks == "low" or k == "even"}
    for name, (d, e, twig, kept) in arms.items():
        r = runs[name] = one(a, start, weight, d, int(years), Clumps(a, a.dry, SMALL, ewes=e) if kept else e, twig, where) | dict(ewes=e)
        print(f"{place} {seed} {picks}, {name}, deer {d:.1f}, ewes {e:.1f}: young {sum(r['rows'][0]['young']):.0f} at first, {sum(r['rows'][-1]['young']):.0f} at last, stood {r['stood']:.1f}, bitten {r['bitten']:.2f}, thin {r['thin']:.2f}, sheep short {r['short']:.2f}, {time.time() - t0:.0f} s", flush=True)
    out = OUT / "runs" / f"{place}-{seed}-{picks}.json"
    out.with_suffix(".part").write_text(json.dumps(dict(taxa=a.wood.taxa, deer=deer, wood=float(a.woods.sum() / a.dry.sum()), native=float(weight.sum() / a.woods.sum()), pace=PACE, versions=a.head["versions"], runs=runs)))
    out.with_suffix(".part").rename(out)


if __name__ == "__main__":
    {"run": run}[sys.argv[1]](*sys.argv[2:])
