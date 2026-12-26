"""Pine seedlings at Mar Lodge as the deer were shot down (docs/predictions.md 152). The set-up alone is known here; what the seedlings did is shut.
python scripts/mar_lodge.py cover     data/raw/cover-highland/e301n785.npz: today's cover, this box alone
scripts/arena.sh scripts/mar_lodge.py run SEED STAGE [WARM [YEARS]]       out/mar-lodge/SEED-STAGE[-bites-N][-pines-N].json; STAGE hill or lowland, weald's slow or quick end of seedlings
uv run python scripts/mar_lodge.py tell
uv run python scripts/mar_lodge.py score PAPER.csv     deer,bitten,cm by year as the paper has them (bitten a share; blank where it tells none), against the judged arm: marks A, B and D
BITES=1: one day's bites a day; PINES=500: seedlings per ha where they are read"""

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

PLACE, BOX = "e301n785", [301_000, 785_000, 311_000, 795_000]  # Glens Derry, Lui and Quoich; its nearest corner 15.3 km from the middle of a kept pinewood

OUT = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / "mar-lodge"
HELD = (0, 0.7, 2, 4, 8, 17)  # deer per km2 each autumn: Rao's last, two between, his 2001, and the middle of his 1990 to 1995
FALL = 8 * (0.7 / 8) ** (np.arange(16) / 15)  # 2001 to 2016, evenly by share; the years between are not told
CLASS = 4  # the seedlings read stand at 0.4 to 0.5 m each January, for how tall the marked ones were is not told
PINES = float(os.environ.get("PINES", 500))  # per ha of the cells read; the 319 marked alone make 1,900 on their plots
NEAR = 2  # cells: open ground within 500 m of native wood is read


def near(what, cells):
    """Cells at most so many from one of `what`, corners counted."""
    p = np.pad(what, cells)
    return np.any([p[cells + i : p.shape[0] - cells + i, cells + j : p.shape[1] - cells + j] for i in range(-cells, cells + 1) for j in range(-cells, cells + 1)], 0)


def run(seed, stage, warm=10, years=6):
    os.environ["COVER"] = "today"
    import jax.numpy as jnp
    import open_hill

    from wights import browse
    from wights.herd import Herd
    from wights.start import founders

    t0, seed, warm, years = time.time(), int(seed), int(warm), int(years)
    a, hill = open_hill.open_hill(PLACE, seed, "low", stage)
    if os.environ.get("BITES") == "1":
        a.body = a.body._replace(one_day=1)
    with np.load(open_hill.HIGHLAND / f"{PLACE}.npz") as z:
        where = hill & near(z["native"] * a.dry >= 0.5, NEAR) & (z["bog"] < 0.5)
    pine, tall = a.wood.taxa.index("pine"), a.wood.heights
    lies = np.asarray(a.wood.state["frac"], float)
    lies = lies / np.maximum(lies.sum(-1, keepdims=True), 1e-9)
    stand = jnp.asarray(where[..., None] * lies * PINES * a.wood.ha, "f4")
    start = dict(a.wood.state), dict(a.plants.state)
    out = {}
    for name, held in {**{f"{d:g}": [d] * (warm + years) for d in HELD}, "fall": [8] * warm + list(FALL)}.items():
        a.wood.state, a.plants.state = dict(start[0]), dict(start[1])
        a.wood.year, a.plants.next, a.culled = 0, None, 0
        a.took = browse.effect(np.zeros((*a.dry.shape, len(a.wood.taxa))))
        a.greet()
        a.herd = Herd(a.plants.land, a.plants.standing(), seed, species=a.body)
        if held[0]:
            founders(a.herd, round(1.2 * held[0] * a.km2), seed=seed)
        rows = []
        for y, d in enumerate(held):
            sdl = a.wood.state["sdl"].at[..., pine, :].set(0)
            a.wood.state = a.wood.state | {"sdl": sdl.at[..., pine, CLASS].set(stand)}
            a.living = y >= warm
            october = 0.0
            for m in range(12):
                if m == 10:
                    october = a.herd.n / a.km2
                a.month(d)
            if a.living:
                left = np.asarray(a.wood.state["sdl"], float)[..., pine, CLASS:].sum(2)[where]
                rows.append(dict(held=d, stood=october, bitten=float(np.asarray(a.took["browse_lost"])[..., pine][where].mean()), cm=float(100 * ((left @ tall[CLASS:]) / left.sum(-1) - tall[CLASS]).mean()),
                                 left=float(left.sum(-1).mean() / a.wood.ha / PINES), eaten=float(a.eaten[where].mean()), offer=float(a.offer.sum(-1)[where].mean()), grass=float(a.herd.standing[..., 0][where].mean())))
        out[name] = rows
        r = {k: np.mean([x[k] for x in rows]) for k in rows[0]}
        print(f"{seed} {stage} {name}: stood {r['stood']:.1f}, leaders bitten {r['bitten']:.3f}, {r['cm']:.1f} cm a year, {r['left']:.2f} left, twig {r['eaten']:.2f} of {r['offer']:.1f} kg per ha, {time.time() - t0:.0f} s", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    end = "".join(f"-{k.lower()}-{os.environ[k]}" for k in ("BITES", "PINES") if k in os.environ)
    (OUT / f"{seed}-{stage}{end}.json").write_text(json.dumps(dict(cells=int(where.sum()), versions=a.head["versions"], runs=out)))


def tell():
    say = lambda v, n: f"{np.mean(v):.{n}f} ({np.min(v):.{n}f} to {np.max(v):.{n}f})"  # noqa: E731
    print("| run | deer held | stood | leaders bitten a year | cm a year | of growth without deer |\n|" + "---|" * 6)
    for end in sorted({f.stem.split("-", 1)[1] for f in OUT.glob("*.json")}):
        runs = [json.loads(f.read_text())["runs"] for f in sorted(OUT.glob(f"[0-9]-{end}.json"))]
        mean = lambda r, d, k: np.mean([x[k] for x in r[d]])  # noqa: E731
        for d in runs[0]:
            if d != "fall":
                print(f"| {end} | {d} | {say([mean(r, d, 'stood') for r in runs], 1)} | {say([mean(r, d, 'bitten') for r in runs], 3)} | {say([mean(r, d, 'cm') for r in runs], 1)} | {say([mean(r, d, 'cm') / mean(r, '0', 'cm') for r in runs], 2)} |")



def ours(deer, end="hill"):
    """Share of leaders bitten and cm a year at a number of deer: by log of the number held, mean of the seeds; under 0.7 straight to none."""
    runs = [json.loads(f.read_text())["runs"] for f in sorted(OUT.glob(f"[0-9]-{end}.json"))]
    held = np.array(HELD, float)
    at = lambda d: np.log(np.maximum(d, held[1])) + np.minimum(d / held[1] - 1, 0)  # noqa: E731
    return [float(np.interp(at(deer), at(held), [np.mean([x[k] for r in runs for x in r[f"{d:g}"]]) for d in HELD])) for k in ("bitten", "cm")]


def score(path):
    import csv

    rows = [{k: float(v) if (v or "").strip() else np.nan for k, v in r.items()} for r in csv.DictReader(open(path))]
    d, b, c = (np.array([r[k] for r in rows]) for k in ("deer", "bitten", "cm"))
    mb, mc = np.array([ours(x) for x in d]).T
    within = lambda m, p, by=1.5: bool(p > 0 and 1 / by <= m / p <= by)  # noqa: E731
    for i in range(len(d)):
        print(f"deer {d[i]:.1f}: bitten {mb[i]:.2f} for {b[i]:.2f}; cm {mc[i]:.1f} for {c[i]:.1f}")
    if (k := np.flatnonzero(np.isfinite(b))).size:
        lo, hi, gap = k[d[k].argmin()], k[d[k].argmax()], np.abs(mb - b)[k].mean()
        print(f"A: mean gap {gap:.3f}; fewest deer {mb[lo] / b[lo]:.2f} times, most {mb[hi] / b[hi]:.2f}:", "met" if gap <= 0.15 and within(mb[lo], b[lo]) and within(mb[hi], b[hi]) else "FAILED")
    if (k := np.flatnonzero(np.isfinite(c))).size:
        few, hi = k[d[k] < 3], k[d[k].argmax()]
        low = within(mc[few].mean(), c[few].mean()) if few.size else None
        print(f"B: under 3 deer {mc[few].mean() if few.size else np.nan:.1f} cm for {c[few].mean() if few.size else np.nan:.1f}; at the most {mc[hi]:.1f} for {c[hi]:.1f}:", "met" if low is not False and abs(mc[hi] - c[hi]) <= 3 else "FAILED")
        print("D:", "FAILED" if (c[k][d[k] <= 8] <= 0).any() else "met", "(does the paper's pine stand still or lose height at any number up to 8?)")


def cover():
    sys.path[:0] = [str(Path(__file__).parent), str(Path("experiments").expanduser())]
    import cover_today as c
    from real_places import COVER
    from shut_squares import FAR, MIDDLES

    near = min(max(BOX[0] / 1000 - x, 0, x - BOX[2] / 1000) ** 2 + max(BOX[1] / 1000 - y, 0, y - BOX[3] / 1000) ** 2 for x, y in MIDDLES) ** 0.5
    if near <= FAR:
        raise ValueError(f"{near:.1f} km from a kept wood")
    kinds = dict(wood=(14, 15, 16, 17), native=(14, 16, 17), felled=(18, 24), water=(1,), grass=(5, 6), bog=(2, 3, 4))
    fine, n = c.scotland(BOX, "HLCM_2024_EUNIS_LEVEL2"), c.CELL // c.FINE
    share = {k: np.isin(fine, v).reshape(40, n, 40, n).mean((1, 3)).astype("f4") for k, v in kinds.items()}
    np.savez_compressed(COVER / f"{PLACE}.npz", head=json.dumps(dict(box=BOX, row_0="north", source="Scotland Habitat and Land Cover Map 2024, EUNIS level 2", credit=c.SAID["credit"]["scotland"])), **share)
    print(PLACE, " ".join(f"{k} {v.mean():.2f}" for k, v in share.items()))


if __name__ == "__main__":
    {"cover": cover, "run": run, "tell": tell, "score": score}[sys.argv[1]](*sys.argv[2:])
