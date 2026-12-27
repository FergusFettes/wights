"""Young trees on open hill under red deer and sheep, Rannoch and the Lakes (docs/predictions.md 128). The ground is wold's; that it is open is assumed: the kept wild wood is cleared but for scattered pieces.
scripts/arena.sh scripts/open_hill.py grass PLACE SEED             how thick the grass stands, before any mouth
scripts/arena.sh scripts/open_hill.py run PLACE SEED PICKS [YEARS] to out/hill/PLACE-SEED-PICKS.json; PICKS low or high, which study says what is picked among young trees
uv run python scripts/open_hill.py tell
COVER=today: Rannoch alone, wood where wold's map of today's cover has it (129), to out/cover
BRACKEN=frozen beside it: bracken stays where it starts, and stands on no bog (148); unset, "mended": weald 96f58a4's, and none on bog (150); BRACKEN= : as weald has it
ENTRY=low|high|flat: single trees, entering by the seed that lands (157)
BOG=none|slow beside it: no tree on mapped peat, or pine and birch at a tenth of their growth there (160); dry: as if it were none. `peat` cuts the map for it"""

import itertools
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / ("cover" if os.environ.get("COVER") == "today" else "hill")
WOOD = 0.10  # share of the dry land still under its old trees, whole cells of the warmer half by lot; assumed. Seed from outside is cut to the same share
MEASURED = 701.0  # kg dry per ha: the thinnest grass on which red deer hinds' eating was measured (Heydon 1993)
DEER = (0, 5, 10, 20)  # per km2 left each autumn
SHEEP = {"none": (0, 0.0), "20": (20, 0.0), "20 twig": (20, 1.0), "50": (50, 0.0), "50 twig": (50, 1.0), "150": (150, 0.0), "150 twig": (150, 1.0)}  # ewes per km2 all year, each with a lamb from May to September; and whether they take twig as readily as live grass
TODAY = OUT.name == "cover"
MAP = Path(os.environ.get("WOLD_AT", "../wold")) / "out/cover-today/rannoch.npz"
PEAT_MAP = Path(os.environ.get("WOLD_AT", "../wold")) / "out/rannoch/peat-map-100m.npz"  # wold bd7d38a
HIGHLAND = Path(__file__).parents[1] / "data/raw/cover-highland"  # scripts/real_places.py cover
if TODAY:
    DEER, SHEEP = (0, 5, 10), {"none": (0, 0.0)}
WARM, OCTOBER, MARCH, BROWSE = 10, 9, 2, 4
PEAT, WET = 0.2, 0.1  # m down to the water of a bog, a guess; pine's and birch's growth there over their best: weald's lower guess, and Welch & Scott 2019's six pines, 0.9 cm a year for our 10


def peat():
    """Rannoch's mapped peat (Carbon and Peatland 2016, wold's cut on hectares) on the cells of 250 m: the share of each under hectares half peat or more, as palimpsest-sim counts them."""
    with np.load(MAP) as z:
        x0, _, _, y1 = json.loads(str(z["head"]))["box"]
    with np.load(PEAT_MAP) as z:
        h = json.loads(str(z["head"]))
        fine = np.nan_to_num(np.repeat(np.repeat(z["peat"], 2, 0), 2, 1)) >= 0.5  # squares of 50 m
        assert h["cell_m"] == 100 and h["row_0"] == "north"
    j, i = (h["box"][3] - y1) // 50, (x0 - h["box"][0]) // 50
    np.savez(HIGHLAND / "rannoch-peat.npz", peat=fine[j : j + 200, i : i + 200].reshape(40, 5, 40, 5).mean((1, 3)), head=json.dumps(dict(credit=h["credit"], licence=h["licence"], box=[x0, y1 - 10000, x0 + 10000, y1])))


def open_hill(place, seed, picks, seedlings=None):
    from wights.arena import Arena
    from wights.standin import Supply

    a = Arena(place, seed, browsing=picks, supply=Supply(thick=1.0), seedlings=seedlings, holds=os.environ.get("HOLDS", "1") != "0")
    warm = a.plants.tas.mean(-1)
    low = a.dry & (warm >= np.median(warm[a.dry]))
    kept = np.zeros(a.dry.shape, bool)
    kept.flat[np.random.default_rng([seed, 8]).choice(np.flatnonzero(low), round(WOOD * a.dry.sum()), replace=False)] = True
    share, out = WOOD, np.zeros(a.dry.shape, bool)
    if TODAY:
        with np.load(MAP if place == "rannoch" else HIGHLAND / f"{place}.npz") as z:
            if json.loads(str(z["head"]))["box"] != a.head["box"]:
                raise ValueError("the map is of another square")
            wood, felled, land = z["wood"].astype(float), z["felled"].astype(float), 1 - z["water"].astype(float)
        share = float((wood * a.dry).sum() / (land * a.dry).sum())
        kept = np.zeros(a.dry.shape, bool)
        kept.flat[np.argsort(-np.where(a.dry, wood, -1.0), axis=None, kind="stable")[: round(share * a.dry.sum())]] = True
        out = felled >= 0.5
    a.woods = kept
    s = a.wood.state
    gone = lambda v: v * kept.reshape(kept.shape + (1,) * (v.ndim - 2)).astype(v.dtype)  # noqa: E731
    a.wood.state = s | {k: gone(s[k]) for k in ("n", "slow")}
    a.wood.ground.now["seed_in"] = a.wood.ground.now["seed_in"] * share
    kind = os.environ.get("BOG", "dry")
    a.bog = None
    if (HIGHLAND / f"{place}-peat.npz").exists():
        with np.load(HIGHLAND / f"{place}-peat.npz") as z:
            a.bog = z["peat"] >= 0.5
    if kind != "dry" and a.bog is None:
        raise ValueError("no peat is cut for this place: open_hill.py peat")
    if kind == "none":
        a.wood.room = np.where(a.bog, 0.0, 1.0)
    elif kind == "slow":  # what the map calls bog is told as poor peat with water PEAT m down all year
        for k, v in (("water_depth", PEAT), ("base_status", 0.1)):
            was = np.array(a.wood.ground.now[k])
            was[a.bog] = np.minimum(was[a.bog], v)
            a.wood.ground.now[k] = was
    if entry := os.environ.get("ENTRY"):  # every tree by itself, entering by the seed that lands, weald's low or high count; flat: single trees on the old entry
        from wights.singles import Singles

        a.wood, a.holds = Singles(a.wood, None if entry == "flat" else entry, seedlings[0] if isinstance(seedlings, tuple) else seedlings, seedlings[1] if isinstance(seedlings, tuple) else None, WET if kind == "slow" else None), a.holds and entry == "flat"  # the counts were made in grass, so its hold is in them
    a.greet()
    a.plants.settled()
    bracken = os.environ.get("BRACKEN", "mended")
    if bracken == "frozen":  # a stand-in till weald's is mended: where it stands after the settling, and none where the map has bog on half the cell
        with np.load(MAP if place == "rannoch" else HIGHLAND / f"{place}.npz") as z:
            a.plants.freeze_bracken(z["bog"] >= 0.5)
    elif bracken == "mended":  # weald 96f58a4 keeps it off peat, but this ground holds none
        with np.load(MAP if place == "rannoch" else HIGHLAND / f"{place}.npz") as z:
            if "bog" in z.files:
                a.plants.bar_bracken(z["bog"] >= 0.5)
            else:
                print(f"{place}: its map tells no bog, so bracken may stand on it", flush=True)
    return a, a.dry & ~kept & ~out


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
            live = np.asarray(a.plants.state["gl_live"], float)
            q = [((live[..., k] * a.plants.frac).sum(-1)[w]).mean() for w in (where, a.woods) for k in a.plants.k]
            print(f"  live kg per ha, open then wood: grass, heather, bracken, wet grass {np.round(q)}")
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
            g = graze(h, ewes(h) if callable(ewes) else ewes, names=KINDS, twig=twig)
            a.eaten += g.eaten[..., BROWSE] / h.ha
            for i, v in enumerate((g.eaten[..., BROWSE].sum(), g.short, g.eaten.sum())):
                sheep[i] += v

    days = np.zeros((12, 2))  # deer-days by month in wood and in all, late years
    rows, thinness, twigs, offers, dead = [], [], [], [], []
    for y in range(WARM + years):
        a.living = y >= WARM  # ten years for deer and grass to come to terms, the trees standing still
        if y == WARM:
            sheep[:] = [0.0] * 3
        october = died = 0
        for m in range(12):
            if m == 10:
                october = h.n / a.km2
            told = a.month(deer, flock)
            died += len(told.deaths)
            if y >= WARM + years // 2:
                days[m] += told.presence[a.woods].sum(), told.presence.sum()
            if m == OCTOBER and a.living:
                thinness.append(thin(a, where))
        if a.living:
            twigs.append(float(a.eaten[where].mean())), offers.append(float(a.offer.sum(-1)[where].mean())), dead.append(died / max(october * a.km2, 1))
            if (y - WARM + 1) % 10 == 0:
                rows.append(dict(year=y - WARM + 1, tall=tall(a, where).round(3).tolist(), **({} if getattr(a, "bog", None) is None else dict(off=tall(a, where & ~a.bog).round(3).tolist(), on=tall(a, where & a.bog).round(3).tolist())), small=float(tall(a, where, 0).sum() - tall(a, where).sum()), deer=october))
    late = slice(years // 2, None)
    part = lambda ms: float(days[ms, 0].sum() / max(days[ms, 1].sum(), 1e-9))  # noqa: E731
    return dict(rows=rows, in_wood=part(list(range(12))), in_wood_winter=part([10, 11, 0, 1, 2, 3]), in_wood_summer=part([4, 5, 6, 7, 8, 9]), by_month=(days[:, 0] / np.maximum(days[:, 1], 1e-9)).round(3).tolist(), thin=float(np.mean(thinness[late])), twig=float(np.mean(twigs[late])), offer=float(np.mean(offers[late])), dead=float(np.mean(dead)), sheep_twig=sheep[0], sheep_short=sheep[1] / max(sheep[1] + sheep[2], 1e-9))


def run(place, seed, picks, years=50):
    OUT.mkdir(parents=True, exist_ok=True)
    t0, out = time.time(), {}
    a, where = open_hill(place, int(seed), picks)
    start = dict(a.wood.state), dict(a.plants.state)
    out = dict(taxa=a.wood.taxa, versions=a.head["versions"], open=int(where.sum()), wood=float(a.woods.sum() / a.dry.sum()), runs={})
    for deer, (name, (ewes, twig)) in itertools.product(DEER, SHEEP.items()):
        r = out["runs"][f"{deer} {name}"] = one(a, where, start, deer, ewes, twig, int(years))
        z = r["rows"][-1]
        print(f"{place} {seed} {picks}: deer {deer}, sheep {name}: {sum(z['tall']):.1f} per ha past 2 m, {z['small']:.0f} under, deer {z['deer']:.1f}, dead {100 * r['dead']:.0f} %, twig {r['twig']:.2f} of {r['offer']:.2f}, thin {r['thin']:.2f}, sheep short {r['sheep_short']:.2f}, in wood {r['in_wood']:.2f}, winter {r['in_wood_winter']:.2f}, {time.time() - t0:.0f} s", flush=True)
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


def tell_today():
    print("| picks | deer held | stood | stems past 2 m per ha of open ground | of no deer, same seed | time in wood, year | November to April | May to October | twigs eaten of offer | dead a year |\n|" + "---|" * 10)
    for picks, deer in itertools.product(("low", "high"), DEER):
        runs = [json.loads(p.read_text()) for p in sorted(OUT.glob(f"rannoch-[0-9]-{picks}.json"))]
        r = [x["runs"][f"{deer} none"] for x in runs]
        t = np.array([sum(x["rows"][-1]["tall"]) for x in r])
        none = np.array([sum(x["runs"]["0 none"]["rows"][-1]["tall"]) for x in runs])
        say = lambda v, d: f"{np.mean(v):.{d}f} ({np.min(v):.{d}f} to {np.max(v):.{d}f})"  # noqa: E731
        print(f"| {picks} | {deer} | {say([x['rows'][-1]['deer'] for x in r], 1)} | {say(t, 0)} | {say(t / none, 3)} | " + " | ".join(say([x[k] for x in r], 2) for k in ("in_wood", "in_wood_winter", "in_wood_summer")) + f" | {say([x['twig'] / x['offer'] for x in r], 2)} | {say([x['dead'] for x in r], 2)} |")
        print(f"  {deer} {picks}: " + ", ".join(f"{runs[0]['taxa'][i]} {v:.1f}" for i, v in sorted(enumerate(np.mean([x['rows'][-1]['tall'] for x in r], 0)), key=lambda z: -z[1])[:5]) + f"; wood {runs[0]['wood']:.2f} of the land, {runs[0]['open']} open cells; by month {np.mean([x['by_month'] for x in r], 0).round(2).tolist()}", file=sys.stderr)


if __name__ == "__main__":
    {"grass": grass, "peat": peat, "run": run, "tell": tell_today if TODAY else tell}[sys.argv[1]](*sys.argv[2:])
