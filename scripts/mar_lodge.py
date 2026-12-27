"""Pine seedlings at Mar Lodge as the deer were shot down (docs/predictions.md 152). The set-up alone is known here; what the seedlings did is shut.
$WOLD_AT/.venv/bin/python scripts/mar_lodge.py cover     data/raw/cover-highland/e301n785.npz: today's cover, this box alone
scripts/arena.sh scripts/mar_lodge.py run SEED STAGE [WARM [YEARS]]       out/mar-lodge/SEED-STAGE[-bites-N][-pines-N].json; STAGE hill or lowland, weald's slow or quick end of seedlings
scripts/arena.sh scripts/mar_lodge.py follow SEED STAGE NAME     out/mar-lodge/follow/NAME-SEED.json: FULL=m, bites by height; LIKED=0.3 beside FULL, pine seedlings taken less at every height; PINNED=1, each January at the height Rao tells; pines of 10 cm in 2002 followed to 2016 (FROM=2009 CM=5 KIND=birch: from another year, height or kind) under the deer counted each year (Rao 2017, opened 26 December: build, no judge now)
uv run python scripts/mar_lodge.py tell | told NAME ...
scripts/arena.sh scripts/mar_lodge.py bites SEED EARLY NAME      out/mar-lodge/for-weald/NAME-EARLY-SEED.npz: bites by height class, 1985 to 2015, EARLY deer per km2 to 1995
uv run python scripts/mar_lodge.py score PAPER.csv     deer,bitten,cm by year as the paper has them (bitten a share; blank where it tells none), against the judged arm: marks A, B and D
BITES=1: one day's bites a day; PINES=500: seedlings per ha where they are read; FULL=0.45 and PACED=hold|open: the mends of 153 and 154; CLASS=4: which 0.1 m of height they stand in"""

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
CLASS = int(os.environ.get("CLASS", 4))  # the seedlings read stand at 0.4 to 0.5 m each January, for how tall the marked ones were is not told
PINES = float(os.environ.get("PINES", 500))  # per ha of the cells read; the 319 marked alone make 1,900 on their plots
NEAR = 2  # cells: open ground within 500 m of native wood is read


def near(what, cells):
    """Cells at most so many from one of `what`, corners counted."""
    p = np.pad(what, cells)
    return np.any([p[cells + i : p.shape[0] - cells + i, cells + j : p.shape[1] - cells + j] for i in range(-cells, cells + 1) for j in range(-cells, cells + 1)], 0)


def run(seed, stage, warm=10, years=6):
    os.environ["COVER"] = "today"
    import open_hill

    from wights import browse
    from wights.herd import Herd
    from wights.start import founders

    t0, seed, warm, years = time.time(), int(seed), int(warm), int(years)
    a, hill = open_hill.open_hill(PLACE, seed, "low", (stage, os.environ["PACED"]) if os.environ.get("PACED") else stage)
    a.wood.full = float(os.environ.get("FULL", 0)) or None
    if os.environ.get("BITES") == "1":
        a.body = a.body._replace(one_day=1)
    with np.load(open_hill.HIGHLAND / f"{PLACE}.npz") as z:
        where = hill & near(z["native"] * a.dry >= 0.5, NEAR) & (z["bog"] < 0.5)
    pine, tall = a.wood.taxa.index("pine"), a.wood.heights
    lies = a.wood.ground_share()
    lies = lies / np.maximum(lies.sum(-1, keepdims=True), 1e-9)
    stand = np.zeros((*lies.shape, len(tall)))
    stand[..., CLASS] = where[..., None] * lies * PINES * a.wood.ha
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
            a.wood.mark(pine, stand)
            a.wood.enter[pine] = 0
            a.living = y >= warm
            october = 0.0
            for m in range(12):
                if m == 10:
                    october = a.herd.n / a.km2
                a.month(d)
            if a.living:
                left = a.wood.marked(pine)[..., CLASS:].sum(2)[where]
                bitten = a.bitten[..., pine, CLASS] if hasattr(a, "bitten") else np.asarray(a.took["browse_lost"])[..., pine]
                rows.append(dict(held=d, stood=october, bitten=float(bitten[where].mean()), cm=float(100 * ((left @ tall[CLASS:]) / left.sum(-1) - tall[CLASS]).mean()),
                                 left=float(left.sum(-1).mean() / a.wood.ha / PINES), eaten=float(a.eaten[where].mean()), offer=float(a.offer.sum(-1)[where].mean()), grass=float(a.herd.standing[..., 0][where].mean())))
        out[name] = rows
        r = {k: np.mean([x[k] for x in rows]) for k in rows[0]}
        print(f"{seed} {stage} {name}: stood {r['stood']:.1f}, leaders bitten {r['bitten']:.3f}, {r['cm']:.1f} cm a year, {r['left']:.2f} left, twig {r['eaten']:.2f} of {r['offer']:.1f} kg per ha, {time.time() - t0:.0f} s", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    end = "".join(f"-{k.lower()}-{os.environ[k]}" for k in ("BITES", "PINES", "FULL", "PACED", "CLASS") if k in os.environ)
    (OUT / f"{seed}-{stage}{end}.json").write_text(json.dumps(dict(cells=int(where.sum()), versions=a.head["versions"], runs=out)))


RAO = Path(os.environ.get("REPORTS", "reports")) / "mar-lodge-rao2017.csv"  # one row a year from 2003, read off its figures by orch
TALL = (9.3, 9.85, 11.4, 12.1, 12.7, 14.75, 15.45, 18.95, 21.45, 23.65, 26.1, 30.6, 38.15, 44.65, 50.45)  # cm, 2002 to 2016, mean of the two glens' medians


def lay(place, seed, stage):
    stage = (stage, os.environ["PACED"]) if os.environ.get("PACED") else stage
    """The hill, the cells read, and the pines' number, all in one."""
    os.environ["COVER"] = "today"
    import open_hill

    a, hill = open_hill.open_hill(place, seed, "low", stage)
    with np.load(open_hill.HIGHLAND / f"{place}.npz") as z:
        where = hill & near(z["native"] * a.dry >= 0.5, NEAR) & (z["bog"] < 0.5)
    lies = a.wood.ground_share()
    lies = lies / np.maximum(lies.sum(-1, keepdims=True), 1e-9)
    a.hill = hill
    return a, where, where[..., None] * lies * PINES * a.wood.ha


def follow(seed, stage, name, warm=10):
    first, cm, kind = int(os.environ.get("FROM", 2003)), float(os.environ.get("CM", 10)), os.environ.get("KIND", "pine")
    import csv

    from wights import browse
    from wights.herd import Herd
    from wights.start import founders

    t0, seed = time.time(), int(seed)
    a, where, stand = lay(PLACE, seed, stage)
    count = [8.0, *(float(r["deer"]) for r in csv.DictReader(open(RAO)))]  # from 2002, whose own is not told apart from 2001
    pine, tall, deer = a.wood.taxa.index(kind), a.wood.heights, count[first - 2002 :]
    a.wood.enter[pine] = 0
    a.wood.full = float(os.environ.get("FULL", 0)) or None
    a.wood.liked[pine] = float(os.environ.get("LIKED", 1))

    def cohort(cm):  # split between the two classes either side
        i = int(np.clip(cm / 10 - 0.5, 0, len(tall) - 2))
        up = float(np.clip((cm / 100 - tall[i]) / (tall[i + 1] - tall[i]), 0, 1))
        marked = np.zeros((*stand.shape, len(tall)), "f4")
        marked[..., i], marked[..., i + 1] = stand * (1 - up), stand * up
        return marked

    marked, pinned = cohort(cm), "PINNED" in os.environ
    def bitten():
        if not hasattr(a, "bitten"):
            return float(np.asarray(a.took["browse_lost"])[..., pine][where].mean())
        n = a.wood.marked(pine).sum(2)[where]
        return float((a.bitten[..., pine, :][where] * n).sum() / n.sum())

    start, out = (dict(a.wood.state), dict(a.plants.state)), {}
    for arm, held in dict(none=[0.0] * (warm + len(deer)), deer=[8.0] * (warm - 1 - (first - 2003)) + count[1 : first - 2002] + deer + deer[-1:]).items():  # a winter's count is what the autumn before left
        a.wood.state, a.plants.state = dict(start[0]), dict(start[1])
        a.wood.mark(pine, marked)
        a.wood.year, a.plants.next, a.culled = 0, None, 0
        a.took = browse.effect(np.zeros((*a.dry.shape, len(a.wood.taxa))))
        a.greet()
        a.herd = Herd(a.plants.land, a.plants.standing(), seed, species=a.body)
        if arm == "deer":
            founders(a.herd, round(1.2 * 8 * a.km2), seed=seed)
        rows, was = [], cm
        for y, d in enumerate(held):
            a.living = y >= warm
            stood = a.herd.n / a.km2
            if pinned and a.living:
                a.wood.mark(pine, cohort(TALL[y - warm]))
                was = TALL[y - warm]
            for _ in range(12):
                a.month(d)
            if a.living:
                left = a.wood.marked(pine).sum(2)[where].sum(0)
                now = 100 * float(left @ tall / left.sum())
                rows.append(dict(year=first + y - warm, stood=stood, bitten=bitten(), cm=now - was, height=now, left=float(left.sum() / marked[where].sum())))
                was = now
        out[arm] = rows
    (OUT / "follow").mkdir(parents=True, exist_ok=True)
    (OUT / "follow" / f"{name}-{seed}.json").write_text(json.dumps(out))
    print(name, seed, "height in 2016", round(out["deer"][-1]["height"], 1), "without deer", round(out["none"][-1]["height"], 1), f"{time.time() - t0:.0f} s", flush=True)


def bites(seed, early, name, warm=10):
    """For weald: the share of pine seedlings bitten by height class, year by year, 1985 to 2015, dry ground and bog apart, with `early` deer per km2 until 1995."""
    import csv

    from wights import browse
    from wights.herd import Herd
    from wights.start import founders

    t0, seed, early = time.time(), int(seed), float(early)
    rao = [float(r["deer"]) for r in csv.DictReader(open(RAO))][:13]
    years = np.arange(1985, 2016)
    count = np.interp(years, [1985, 1995, 1998, 2001, *range(2003, 2016)], [early, early, 8, 8, *rao])
    a, dry, stand = lay(PLACE, seed, "hill")
    sys.path.insert(0, str(Path(__file__).parent))
    import open_hill

    with np.load(open_hill.HIGHLAND / f"{PLACE}.npz") as z:
        wet = a.hill & near(z["native"] * a.dry >= 0.5, NEAR) & (z["bog"] >= 0.5)
    pine = a.wood.taxa.index("pine")
    a.wood.enter[pine] = 0
    a.wood.full = float(os.environ.get("FULL", 0)) or None
    a.wood.liked[pine] = float(os.environ.get("LIKED", 1))
    lies = a.wood.ground_share()
    here = np.zeros((*stand.shape, len(a.wood.heights)), "f4")
    here[..., 1] = (dry | wet)[..., None] * lies / np.maximum(lies.sum(-1, keepdims=True), 1e-9) * PINES * a.wood.ha
    a.took = browse.effect(np.zeros((*a.dry.shape, len(a.wood.taxa))))
    a.greet()
    a.herd = Herd(a.plants.land, a.plants.standing(), seed, species=a.body)
    founders(a.herd, round(1.2 * early * a.km2), seed=seed)
    stood, share = [], []
    for y, d in enumerate([early] * (warm - 1) + [*count, count[-1]]):  # a winter's count is what the autumn before left
        a.living = y >= warm
        now = a.herd.n / a.km2
        a.wood.mark(pine, here)
        for _ in range(12):
            a.month(d)
        if a.living:
            stood.append(now)
            share.append([a.bitten[..., pine, :][on].mean(0) for on in (dry, wet)])
    share = np.array(share, "f4")
    (OUT / "for-weald").mkdir(parents=True, exist_ok=True)
    np.savez(OUT / "for-weald" / f"{name}-{early:g}-{seed}.npz", year=years, counted=count, stood=stood, ground=["dry", "bog"], cells=[dry.sum(), wet.sum()], seedling_bitten=share, seedling_killed=share * browse.KILL)
    print(name, early, seed, "cells", dry.sum(), wet.sum(), "bitten at 0.1 to 0.2 m, dry", share[::5, 0, 1].round(2), "bog", share[::5, 1, 1].round(2), f"{time.time() - t0:.0f} s", flush=True)


def told(*names):
    import csv

    paper = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(open(RAO))]
    for name in names:
        runs = [json.loads(f.read_text()) for f in sorted((OUT / "follow").glob(f"{name}-[0-9].json"))]
        g = lambda arm, k: np.mean([[x[k] for x in r[arm]] for r in runs], 0)  # noqa: B023, E731
        print(f"\n{name}, {len(runs)} seeds\n| year | deer counted | ours stood | leaders bitten, Rao | ours | height, Rao | ours | ours without deer |\n|" + "---|" * 8)
        for i, r in enumerate(paper):
            print(f"| {2003 + i} | {r['deer']:g} | {g('deer', 'stood')[i]:.1f} | {r['bitten']:.2f} | {g('deer', 'bitten')[i]:.2f} | {TALL[i + 1]:.0f} | {g('deer', 'height')[i]:.0f} | {g('none', 'height')[i]:.0f} |")
        gap = np.abs(g("deer", "bitten") - [r["bitten"] for r in paper])
        print(f"mean gap in bites {gap.mean():.3f}; of 2003 to 2008 {g('deer', 'bitten')[:6].mean():.2f} for {np.mean([r['bitten'] for r in paper[:6]]):.2f}, 2011 to 2016 {g('deer', 'bitten')[8:].mean():.2f} for 0")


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
    sys.path[:0] = [str(Path(__file__).parent), str(Path(os.environ.get("WOLD_AT", "../wold")) / "experiments")]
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
    {"cover": cover, "run": run, "tell": tell, "score": score, "follow": follow, "bites": bites, "told": told}[sys.argv[1]](*sys.argv[2:])
