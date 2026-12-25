"""Deer with wolves and without, a hundred years on whole packs' ground (docs/predictions.md 124).
scripts/arena.sh scripts/wolves.py run PLACE SEED [YEARS] [ARM ...]    to out/wolves/PLACE-SEED.json
uv run python scripts/wolves.py tell"""

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / "wolves"
ARMS = {"no deer": ("low", None), "alone": ("low", None), "wolves": ("low", {}), "few": ("low", "FEW"), "many": ("low", "MANY"), "alone, high": ("high", None), "wolves, high": ("high", {})}
PLACES = ("arran", "breckwide")


def run(place, seed, years=100, *arms):
    from wights import wolves
    from wights.arena import arena

    OUT.mkdir(parents=True, exist_ok=True)
    t0, out = time.time(), {"runs": {}}
    for arm in arms or ARMS:
        browsing, ways = ARMS[arm]
        a = arena(place, "high", int(seed), browsing=browsing)
        if arm == "no deer":
            a.herd.reorder(np.empty(0, int))
        ways = getattr(wolves, ways) if isinstance(ways, str) else ways
        w = None if ways is None else wolves.Wolves(a.herd, int(seed), wolves.Ways(**ways), closed=place == "arran")
        rows = []
        for _ in range(int(years)):
            was = sum(w.took.values()) if w else 0
            r = {k: np.round(v, 4).tolist() for k, v in a.year(first=w and w.month).items()}
            rows.append(r | ({"wolves": w.n, "packs": len(w.packs), "killed": (sum(w.took.values()) - was) / a.km2, "sizes": [p.n for p in w.packs]} if w else {}))
        out["runs"][arm] = {"rows": rows, "took": w.took if w else {}}
        out |= {"taxa": a.wood.taxa, "km2": a.km2, "versions": a.head["versions"]}
        last = rows[len(rows) // 5 :]
        print(f"{place} {seed} {arm}: deer {np.mean([r['october'] for r in last]):.2f}, young {sum(rows[-1]['young']):.0f}" + (f", wolves {np.mean([r['wolves'] for r in last]):.1f} in {np.mean([r['packs'] for r in last]):.1f} packs, kill {np.mean([r['killed'] for r in last]):.2f} per km2, took {w.took}" if w else "")
              + f", {time.time() - t0:.0f} s", flush=True)
        (OUT / f"{place}-{seed}.json").write_text(json.dumps(out))


def tell():
    print("Years 21 on; young wood over the last ten. Mean of the seeds (lowest to highest).\n")
    print("| place | arm | deer in October per km2 | against alone | years a tenth or more died, not by wolves, of 100 | worst fall in a year, % | highest over lowest autumn | killed by wolves, % of October's | wolves to a pack, December | wolves last | stems under 3 m, % of no deer | 3 to 10 m |")
    print("|" + "---|" * 12)
    for place in PLACES:
        runs = [json.loads(p.read_text())["runs"] for p in sorted(OUT.glob(f"{place}-[0-9].json"))]
        for arm in list(ARMS)[1:]:
            cells = []
            for r in runs:
                if arm not in r:
                    continue
                late = r[arm]["rows"][20:]
                deer = np.array([x["october"] for x in late])
                alone = np.mean([x["october"] for x in r["alone, high" if "high" in arm else "alone"]["rows"][20:]])
                dead = np.array([x["died"] for x in late]) / np.maximum(deer, 1e-9)
                of = lambda k: 100 * sum(sum(x[k]) for x in r[arm]["rows"][-10:]) / sum(sum(x[k]) for x in r["no deer"]["rows"][-10:])  # noqa: B023, E731
                sizes = [n for x in late for n in x.get("sizes", ())]
                cells.append([deer.mean(), deer.mean() / alone, 100 * (dead >= 0.1).mean(), 100 * (1 - deer[1:] / np.maximum(deer[:-1], 1e-9)).max(), deer.max() / max(deer.min(), 1e-9), 100 * sum(x.get("killed", 0) for x in late) / deer.sum(),
                              np.mean(sizes) if sizes else 0, sum(1 for x in r[arm]["rows"] if x.get("wolves", 0)), of("young"), of("poles")])
            if cells:
                c = np.array(cells)
                print(f"| {place} | {arm} | " + " | ".join(f"{m:.{d}f} ({a:.{d}f} to {b:.{d}f})" for m, a, b, d in zip(c.mean(0), c.min(0), c.max(0), (1, 2, 0, 0, 1, 0, 1, 0, 0, 0))) + " |")


if __name__ == "__main__":
    {"run": run, "tell": tell}[sys.argv[1]](*sys.argv[2:])
