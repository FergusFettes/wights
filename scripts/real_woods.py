"""Young trees in the woods of a real Highland place at its counted deer (docs/predictions.md 140). Needs its ground (scripts/arena_ground.py), its cover and out/real/places.json (scripts/real_places.py).
python scripts/real_woods.py run PLACE SEED PICKS [YEARS]     to out/real/runs/PLACE-SEED-PICKS.json: with no deer (low alone) and with those counted"""

import json
import os
import sys
import time

import numpy as np

os.environ["COVER"] = "today"
import open_hill

OUT = open_hill.OUT.parent / "real"
WARM, THICK = 10, 7.0  # years with the trees still; cm, where the survey's young trees end


def one(a, start, weight, deer, years):
    from wights import browse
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

    rows, stood, bitten = [dict(year=0, young=young())], [], []
    for y in range(WARM + years):
        a.living = y >= WARM
        for m in range(12):
            if m == 11:
                stood.append(h.n / a.km2)  # after the season's shooting
            a.month(deer)
            if m == 0:
                offer = a.offer.copy()
        if a.living:
            bitten.append(float(mean(a.took["browse_lost"] * offer).sum() / max(mean(offer).sum(), 1e-9)))
            if (y - WARM + 1) % 10 == 0:
                rows.append(dict(year=y - WARM + 1, young=young()))
    return dict(rows=rows, stood=float(np.mean(stood[-years:])), bitten=float(np.mean(bitten[-10:])))


def run(place, seed, picks, years=30):
    (OUT / "runs").mkdir(parents=True, exist_ok=True)
    t0, deer = time.time(), json.loads((OUT / "places.json").read_text())[place]["deer"]
    a, _ = open_hill.open_hill(place, int(seed), picks)
    with np.load(open_hill.HIGHLAND / f"{place}.npz") as z:
        weight = z["native"] * a.woods
    if weight.sum() < 1:  # under 6 ha of native wood on its wooded cells
        weight = a.woods.astype(float)
    start, runs = (dict(a.wood.state), dict(a.plants.state)), {}
    for d in (0.0, deer) if picks == "low" else (deer,):
        r = runs["none" if d == 0 else "counted"] = one(a, start, weight, d, int(years))
        print(f"{place} {seed} {picks}, {d:.1f}: young {sum(r['rows'][0]['young']):.0f} at first, {sum(r['rows'][-1]['young']):.0f} at last, stood {r['stood']:.1f}, bitten {r['bitten']:.2f}, {time.time() - t0:.0f} s", flush=True)
    out = OUT / "runs" / f"{place}-{seed}-{picks}.json"
    out.with_suffix(".part").write_text(json.dumps(dict(taxa=a.wood.taxa, deer=deer, wood=float(a.woods.sum() / a.dry.sum()), native=float(weight.sum() / a.woods.sum()), versions=a.head["versions"], runs=runs)))
    out.with_suffix(".part").rename(out)


if __name__ == "__main__":
    {"run": run}[sys.argv[1]](*sys.argv[2:])
