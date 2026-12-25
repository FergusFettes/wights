"""Few deer in wild wood: is it food or body that kills grown hinds (docs/predictions.md 125)?
scripts/arena.sh scripts/few_split.py run PLACE SEED [YEARS]   to out/split/PLACE-SEED.json;   uv run python scripts/few_split.py tell
SPLIT=homes: the arms of 126 on where homes lie, to out/homes; SPLIT=bite: those of 127; SPLIT=thin: those of 130."""

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / os.environ.get("SPLIT", "split")
UP, DOWN = dict(gut=59.0 * 1.1, bite=125.0), dict(gut=59.0 * 0.9, bite=95.0)
CHEAP, DEAR = dict(keep_winter=0.45, keep_summer=0.63), dict(keep_winter=0.57, keep_summer=0.80)
ARMS = {"plain": (1, {}), "food twice": (2, {}), "upkeep low": (1, CHEAP), "upkeep high": (1, DEAR), "intake high": (1, UP), "intake low": (1, DOWN), "body at its best": (1, CHEAP | UP)}
HOMES = {"plain": (1, {}), "drift 0": (1, dict(drift=0.0)), "drift 0.01": (1, dict(drift=0.01)), "settle 0": (1, dict(settle=0.0)), "settle 500": (1, dict(settle=500.0)), "better homes": (1, {}), "drift 0.01, food twice": (2, dict(drift=0.01))}
BITE = {"plain": (1, {}), "thick": (1, dict(thick=1.0)), "full 600": (1, dict(full=600.0)), "full 1900": (1, dict(full=1900.0)), "thick, full 600": (1, dict(thick=1.0, full=600.0)), "hunger 0.02": (1, dict(hunger=0.02)), "hunger 0.08": (1, dict(hunger=0.08))}
T = dict(thick=1.0, one_day=1)
THIN = {"plain": (1, {}), "middle": (1, T | dict(thin=1)), "low": (1, T | dict(thin=3)), "high": (1, T | dict(thin=2)), "middle, two days' biting": (1, dict(thick=1.0, thin=1))}
SET = {"thin": THIN, "homes": HOMES, "bite": BITE}.get(OUT.name, ARMS)
FEW, SKIP = 0.7, 3
CAUSES = ("accident", "newborn", "hunger", "left", "drowned")


def box(v, r=4):
    c = np.pad(np.pad(v, r).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    w = 2 * r + 1
    return c[w:, w:] - c[:-w, w:] - c[w:, :-w] + c[:-w, :-w]


def near(v, dry):
    """Mean over the dry land of a square of 2.25 km, about a hind's range."""
    return box(v * dry) / np.maximum(box(dry), 1e-9)


def about(a, of=(0, 3)):
    """Live grass about each deer's home, kg/ha; `of`: which foods."""
    h, dry = a.herd, a.dry.astype(float)
    r, c = ((h.a[k] // h.land.size).astype(int).clip(0, n - 1) for k, n in zip(("hy", "hx"), dry.shape))
    return near(h.standing[..., list(of)].sum(-1), dry)[r, c]


def one(place, seed, much, body, years, better=False):
    from wights.arena import arena
    from wights.standin import Supply

    body = dict(body)
    floor = Supply(thick=1.0) if body.pop("thick", 0) else None
    a = arena(place, "high", seed, wood=False, body=body, supply=floor)
    h, p = a.herd, a.plants
    plain = p.much
    p.much = lambda y: much * plain(y)
    good = np.ones(h.n, bool)
    if better:
        g = about(a)
        good = g >= np.median(g)
    h.reorder(np.flatnonzero(good & (np.random.default_rng([seed, 5]).random(h.n) < FEW * a.km2 / good.sum())))
    n, hinds, when, why, live, calf, fat = [], [], np.zeros(12), np.zeros(5), {}, [], []
    before = None
    for y in range(years):
        for m in range(12):
            if m == 10:
                age, sex, who = h.years, h.a["sex"], h.a["ident"]
                if y >= SKIP:
                    n.append(h.n), hinds.append(int(((sex == 0) & (age >= 1)).sum()))
                    if before:
                        for k, w in before.items():
                            live.setdefault(k, []).append([len(w), int(np.isin(w, who).sum())])
                        calf.append([int(((sex == 0) & (age >= 3)).sum()), int((h.a["calf"][(sex == 0) & (age >= 3)] >= 0).sum())])
                    fat.append(float(100 * h.fat_share[(sex == 0) & (age >= 2) & (age < 9)].mean()))
                before = {"calves": who[age < 1], "yearlings": who[(age >= 1) & (age < 2)], "prime hinds": who[(sex == 0) & (age >= 2) & (age < 9)], "prime stags": who[(sex == 1) & (age >= 2) & (age < 9)], "old": who[age >= 9]}
            out = a.month()
            d = out.deaths
            if y >= SKIP and len(d):
                prime = d[(d[:, 5] == 0) & (d[:, 4] >= 730) & (d[:, 4] < 9 * 365)]
                when[m] += len(prime)
                why += np.bincount(prime[:, 2], minlength=5)[:5]
    grow = lambda v: float(np.exp(np.polyfit(np.arange(len(v)), np.log(np.maximum(v, 1)), 1)[0]) - 1)  # noqa: E731
    return dict(grow=grow(hinds), all=grow(n), first=n[0], last=n[-1], live={k: float(np.sum(v, 0)[1] / max(np.sum(v, 0)[0], 1)) for k, v in live.items()}, calf=float(np.sum(calf, 0)[1] / np.sum(calf, 0)[0]), when=when.tolist(), why=why.tolist(), fat=float(np.mean(fat)))


def run(place, seed, years=15):
    OUT.mkdir(parents=True, exist_ok=True)
    t0, out = time.time(), {}
    for arm, (much, body) in SET.items():
        r = out[arm] = one(place, int(seed), much, body, int(years), arm == "better homes")
        print(f"{place} {seed} {arm}: hinds {100 * r['grow']:+.1f} % a year, {r['first']} to {r['last']} deer, prime hinds {r['live'].get('prime hinds', np.nan):.3f}, calf at foot {r['calf']:.2f}, dead by month {np.array(r['when']).astype(int)}, why {dict(zip(CAUSES, map(int, r['why'])))}, fat {r['fat']:.1f}, {time.time() - t0:.0f} s", flush=True)
        (OUT / f"{place}-{seed}.json").write_text(json.dumps(out))


def tell():
    print("| place | arm | hinds' growth a year | prime hinds | prime stags | calves from November | yearlings | nine and over | calf at foot in October | fat of prime hinds, % | their deaths January to April | by hunger | drowned |")
    print("|" + "---|" * 13)
    for place in ("breckwide", "arran", "humber"):
        runs = [json.loads(p.read_text()) for p in sorted(OUT.glob(f"{place}-[0-9].json"))]
        for arm in SET:
            c = np.array([[r[arm]["grow"], *(r[arm]["live"][k] for k in ("prime hinds", "prime stags", "calves", "yearlings", "old")), r[arm]["calf"], r[arm]["fat"], sum(r[arm]["when"][:4]) / max(sum(r[arm]["when"]), 1), *(r[arm]["why"][k] / max(sum(r[arm]["why"]), 1) for k in (2, 4))] for r in runs if arm in r])
            if len(c):
                print(f"| {place} | {arm} | " + " | ".join(f"{m:.{d}f} ({a:.{d}f} to {b:.{d}f})" for m, a, b, d in zip(c.mean(0), c.min(0), c.max(0), (3, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2))) + " |")


if __name__ == "__main__":
    {"run": run, "tell": tell}[sys.argv[1]](*sys.argv[2:])
