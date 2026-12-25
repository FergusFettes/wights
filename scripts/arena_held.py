"""Today's deer held at a number, or left alone, for a hundred years on the standing places (docs/predictions.md 123).
scripts/arena.sh scripts/arena_held.py run PLACE SEED [YEARS]    every number and both studies of what deer pick, to out/arena/PLACE-SEED.json
uv run python scripts/arena_held.py tell                          one table"""

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HELD = {"0": 0, "2": 2, "5": 5, "10": 10, "20": 20, "unshot": None}
OUT = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / "arena"
PLACES = ("lakes", "humber", "breckland", "rannoch")


def run(place, seed, years=100):
    from wights.arena import arena

    OUT.mkdir(parents=True, exist_ok=True)
    path, t0 = OUT / f"{place}-{seed}.json", time.time()
    out = {"years": int(years), "runs": {}}
    for browsing in ("low", "high"):
        for name, held in reversed(HELD.items()):  # unshot first: a number it never passed takes no deer, so that run is the same one to the bit
            if name == "0" and browsing == "high":
                continue  # no deer, no picking
            free = out["runs"].get(f"{browsing} unshot")
            if held and held > 2 and max(r["october"] for r in free) <= held:
                out["runs"][f"{browsing} {name}"] = free
                continue
            a = arena(place, "low" if held is not None and held <= 2 else "high", int(seed), browsing=browsing)
            if held == 0:
                a.herd.reorder(np.empty(0, int))
            rows = [{k: np.round(v, 4).tolist() for k, v in a.year(held).items()} for _ in range(int(years))]
            out |= {"taxa": a.wood.taxa, "versions": a.head["versions"]}
            out["runs"][f"{browsing} {name}"] = rows
            print(f"{place} {seed} {browsing} {name}: deer {np.mean([r['october'] for r in rows[20:]]):.1f}, young {sum(rows[-1]['young']):.0f}, {time.time() - t0:.0f} s", flush=True)
    path.write_text(json.dumps(out))


def tell():
    """Years 21 on for the deer, the last ten for the trees; mean of the seeds and, in brackets, the lowest and highest of them. Trees against no deer on the same seed."""
    print("| place | picking | held | deer in October per km2 | worst winter, % dead | years a tenth or more died, of 100 | young wood eaten, % of offer | stems under 3 m, % of no deer | 3 to 10 m | trunk area |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for place in PLACES:
        runs = [json.loads(p.read_text()) for p in sorted(OUT.glob(f"{place}-[0-9].json"))]
        for browsing in ("low", "high"):
            for name in list(HELD)[1:]:
                cells = []
                for r in runs:
                    a, none = r["runs"][f"{browsing} {name}"], r["runs"]["low 0"]
                    late = a[20:]
                    dead = np.array([x["died"] / max(x["october"] + x["died"], 1e-9) for x in late])
                    of = lambda k: 100 * sum(sum(x[k]) for x in a[-10:]) / sum(sum(x[k]) for x in none[-10:])  # noqa: B023, E731
                    cells.append([np.mean([x["october"] for x in late]), 100 * dead.max(), 100 * (dead >= 0.1).mean(), 100 * sum(x["eaten"] for x in late) / sum(x["offer"] for x in late), of("young"), of("poles"), of("basal")])
                if cells:
                    c = np.array(cells)
                    print(f"| {place} | {browsing} | {name} | " + " | ".join(f"{m:.{d}f} ({a:.{d}f} to {b:.{d}f})" for m, a, b, d in zip(c.mean(0), c.min(0), c.max(0), (1, 0, 0, 0, 0, 0, 0))) + " |")


if __name__ == "__main__":
    {"run": run, "tell": tell}[sys.argv[1]](*sys.argv[2:])
