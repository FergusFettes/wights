"""Bare Arran, seed blowing in, and deer that nobody holds: do they keep the wood down, and live well by it (docs/predictions.md 132)?
scripts/arena.sh scripts/bare_island.py run SEED PICKS START [YEARS]   START deer per km2 at first; to out/bare/SEED-PICKS-START.json, a row a year
uv run python scripts/bare_island.py tell"""

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / "bare"


def run(seed, picks, start, years=100):
    from wights.arena import Arena
    from wights.herd import Herd
    from wights.start import founders

    OUT.mkdir(parents=True, exist_ok=True)
    a, t0, rows = Arena("arran", int(seed), browsing=picks), time.time(), []
    a.wood.state = dict(a.wood.state) | {k: a.wood.state[k] * 0 for k in ("n", "slow")}
    a.greet()
    a.plants.settled()
    h = a.herd = Herd(a.plants.land, a.plants.standing(), a.seed, species=a.body)
    if float(start):
        founders(h, round(float(start) * a.km2), seed=a.seed)
    before = None
    for y in range(int(years)):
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
                grass = float(h.standing[a.dry][:, [0, 3]].sum(-1).mean())
            a.month()
        stems, _, tall = a.stems
        over = np.where(tall >= 2, stems, 0).sum((-1, -2))
        crowns = a.wood.shade()[1][a.dry]
        rows.append(dict(year=y + 1, deer=october, prime=prime, fat=fat, grass=grass, over=float(over[a.dry].mean()), crowns=float(crowns.mean()), wooded=float((crowns >= 0.5).mean()), offer=float(a.offer.sum(-1)[a.dry].mean()), eaten=float(a.eaten[a.dry].mean()),
                         taxa=np.where(tall >= 2, stems, 0).sum(-1)[a.dry].mean(0).round(2).tolist()))
        if y % 10 == 9 or y == 1:
            r = rows[-1]
            print(f"arran {seed} {picks} from {start}, year {y + 1}: deer {r['deer']:.1f} per km2, prime hinds {r['prime'] or 0:.2f}, live grass in January {r['grass']:.0f}, over 2 m {r['over']:.0f} per ha, crowns {r['crowns']:.2f}, wooded {r['wooded']:.2f}, twig {r['eaten']:.1f} of {r['offer']:.1f}, {time.time() - t0:.0f} s", flush=True)
            (OUT / f"{seed}-{picks}-{start}.json").write_text(json.dumps(dict(taxa=a.wood.taxa, versions=a.head["versions"], rows=rows)))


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


if __name__ == "__main__":
    {"run": run, "tell": tell}[sys.argv[1]](*sys.argv[2:])
