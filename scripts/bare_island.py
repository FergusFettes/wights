"""Bare Arran, seed blowing in, and deer that nobody holds: do they keep the wood down, and live well by it (docs/predictions.md 132)?
scripts/arena.sh scripts/bare_island.py run SEED PICKS START [YEARS]   START deer per km2 at first; to out/bare/SEED-PICKS-START.json, a row a year
PACKS=none|few|middle|many: a tenth of the wild wood left standing, and wolves let loose in year 6 at that end of their numbers (133), to out/packs/SEED-PACKS-START.json
uv run python scripts/bare_island.py tell"""

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / ("packs" if "PACKS" in os.environ else "bare")
PACKS, WOOD, ARRIVE = os.environ.get("PACKS"), 0.10, 5


def run(seed, picks, start, years=100):
    from wights.arena import Arena
    from wights.herd import Herd
    from wights.start import founders

    OUT.mkdir(parents=True, exist_ok=True)
    a, t0, rows = Arena("arran", int(seed), browsing=picks), time.time(), []
    left = np.zeros(a.dry.shape)
    if PACKS:  # whole cells of the warmer half by lot, as on the hills of 128
        warm = a.plants.tas.mean(-1)
        left.flat[np.random.default_rng([a.seed, 8]).choice(np.flatnonzero(a.dry & (warm >= np.median(warm[a.dry]))), round(WOOD * a.dry.sum()), replace=False)] = 1
    a.wood.state = dict(a.wood.state) | {k: v * left.reshape(left.shape + (1,) * (v.ndim - 2)).astype(v.dtype) for k in ("n", "slow") for v in [a.wood.state[k]]}
    a.greet()
    a.plants.settled()
    h = a.herd = Herd(a.plants.land, a.plants.standing(), a.seed, species=a.body)
    if float(start):
        founders(h, round(float(start) * a.km2), seed=a.seed)
    before = wolves = None
    for y in range(int(years)):
        if PACKS not in (None, "none") and y == ARRIVE:
            from wights.wolves import FEW, MANY, Ways, Wolves

            wolves = Wolves(h, seed=a.seed, ways=Ways(**{"few": FEW, "middle": {}, "many": MANY}[PACKS]), closed=True)
        had = sum(wolves.took.values()) if wolves else 0
        prime = None
        for m in range(12):
            if m == 10:
                who = h.a["ident"]
                if before is not None and len(before):
                    prime = float(np.isin(before, who).mean())
                before = who[(h.a["sex"] == 0) & (h.years >= 2) & (h.years < 9)]
                october = h.n / a.km2
                fat = float(100 * h.fat_share.mean()) if h.n else None
            if m == 0:
                stood = h.n
                grass = float(h.standing[a.dry][:, [0, 3]].sum(-1).mean())
            a.month(first=wolves.month if wolves else None)
        stems, _, tall = a.stems
        over = np.where(tall >= 2, stems, 0).sum((-1, -2))
        crowns = a.wood.shade()[1][a.dry]
        pack = dict(wolves=wolves.n if wolves else 0, packs=len(wolves.packs) if wolves else 0, took=(sum(wolves.took.values()) - had) / max(stood, 1) if wolves else 0.0)
        rows.append(pack | dict(year=y + 1, deer=october, prime=prime, fat=fat, grass=grass, over=float(over[a.dry].mean()), crowns=float(crowns.mean()), wooded=float((crowns >= 0.5).mean()), offer=float(a.offer.sum(-1)[a.dry].mean()), eaten=float(a.eaten[a.dry].mean()),
                         taxa=np.where(tall >= 2, stems, 0).sum(-1)[a.dry].mean(0).round(2).tolist()))
        if y % 10 == 9 or y == 1:
            r = rows[-1]
            print(f"arran {seed} {picks} from {start}, year {y + 1}: deer {r['deer']:.1f} per km2, prime hinds {r['prime'] or 0:.2f}, live grass in January {r['grass']:.0f}, over 2 m {r['over']:.0f} per ha, crowns {r['crowns']:.2f}, wooded {r['wooded']:.2f}, twig {r['eaten']:.1f} of {r['offer']:.1f}, wolves {r['wolves']} in {r['packs']}, took {r['took']:.2f}, {time.time() - t0:.0f} s", flush=True)
            (OUT / f"{seed}-{PACKS or picks}-{start}.json").write_text(json.dumps(dict(taxa=a.wood.taxa, versions=a.head["versions"], rows=rows)))


def tell():
    print("| picks | deer at first | year | deer per km2 | prime hinds, ten years | live grass in January | stems over 2 m per ha | land under wood |\n|" + "---|" * 8)
    say = lambda v, d: f"{np.mean(v):.{d}f} ({np.min(v):.{d}f} to {np.max(v):.{d}f})"  # noqa: E731
    runs = {}
    for p in sorted(OUT.glob("*.json")):
        _, picks, start = p.stem.split("-")
        runs.setdefault((picks, start), []).append(json.loads(p.read_text())["rows"])
    for (picks, start), rs in sorted(runs.items()):
        for y in (10, 20, 30, 50, 70, 100):
            r = [x[y - 10 : y] for x in rs if len(x) >= y]
            if r:
                live = [np.mean([v["prime"] for v in x if v["prime"] is not None] or [np.nan]) for x in r]
                print(f"| {picks} | {start} | {y} | {say([x[-1]['deer'] for x in r], 1)} | {say(live, 2)} | " + " | ".join(say([x[-1][k] for x in r], d) for k, d in (("grass", 0), ("over", 0), ("wooded", 2))) + " |")


def tell_packs():
    print("| wolves | seed | wolves gone in year | wolves, mean of years 51 to 100 | deer per km2, the same years | lowest and highest after year 20 | taken a year | prime hinds | worst year | stems over 2 m per ha, year 100 | land under wood, year 50 | year 100 |\n|" + "---|" * 12)
    for packs in ("none", "few", "middle", "many"):
        for p in sorted(OUT.glob(f"*-{packs}-*.json")):
            r = json.loads(p.read_text())["rows"]
            get = lambda k, r=r: np.array([np.nan if x[k] is None else x[k] for x in r], float)
            w, d, live = get("wolves"), get("deer"), get("prime")
            gone = next((x["year"] for x in r[ARRIVE:] if not x["wolves"]), "never") if packs != "none" else ""
            print(f"| {packs} | {p.stem.split('-')[0]} | {gone} | {w[50:].mean():.1f} | {d[50:].mean():.1f} | {d[20:].min():.1f} to {d[20:].max():.1f} | {get('took')[20:].mean():.2f} | {np.nanmean(live[40:]):.2f} | {np.nanmin(live[20:]):.2f} | {r[-1]['over']:.0f} | {r[min(49, len(r) - 1)]['wooded']:.2f} | {r[-1]['wooded']:.2f} |")


if __name__ == "__main__":
    {"run": run, "tell": tell_packs if PACKS else tell}[sys.argv[1]](*sys.argv[2:])
