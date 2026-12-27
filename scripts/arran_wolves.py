"""Arran with deer that nobody holds, and wolves that kill what they need (docs/predictions.md 161).
uv run python scripts/arran_wolves.py bogs                     wold's two grown bogs on our cells, to data/raw/cover-highland/arran-bog-{drier,wetter}.npz
scripts/arena.sh scripts/arran_wolves.py run SEED ARM BOG [YEARS]   ARM none|least|most; to out/arran-wolves/BOG-ARM-SEED.json, a row a year, and .npz, maps every 20 years
uv run python scripts/arran_wolves.py tell                     the table, and out/arran-wolves/maps.png"""

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parents[1]
OUT, BOGS = Path(os.environ.get("WIGHTS_OUT", ROOT / "out")) / "arran-wolves", ROOT / "data/raw/cover-highland"
GROWN = {"drier": "bogs-in-parts-by-cell-a1ade48-coast", "wetter": "peat-usual-by-cell-a1ade48-coast"}  # palimpsest's two bounds
BOX, ARMS = (185_000, 619_000, 207_000, 653_000), ("none", "least", "most")
DEEP, PEAT, WET, WOOD, START, ARRIVE = 0.5, 0.2, 0.1, 0.10, 5.0, 5  # m of peat that is bog; m down to its water; growth there; wood left; deer per km2; years before wolves


def bogs():
    for name, folder in GROWN.items():
        with np.load(Path(os.environ.get("WOLD_AT", "../wold")) / f"out/{folder}/arran-today.npz") as z:
            fine = np.zeros((340, 220))
            j, i = ((BOX[3] - z["cell_y"]) // 100).astype(int), ((z["cell_x"] - BOX[0]) // 100).astype(int)
            ok = (j >= 0) & (j < 340) & (i >= 0) & (i < 220)
            fine[j[ok], i[ok]] = z["cell_bog"][-1][ok] >= DEEP
            label = str(z["label"])
        share = np.repeat(np.repeat(fine, 2, 0), 2, 1).reshape(136, 5, 88, 5).mean((1, 3))
        np.savez(BOGS / f"arran-bog-{name}.npz", bog=share, head=json.dumps(dict(label=label, folder=folder, box=BOX)))
        print(name, "cells half bog or more", int((share >= 0.5).sum()))


def run(seed, arm, bog, years=200):
    from wights.arena import Arena
    from wights.herd import Herd
    from wights.singles import Singles
    from wights.standin import Supply
    from wights.start import founders
    from wights.wolves import APPETITE, Ways, Wolves

    OUT.mkdir(parents=True, exist_ok=True)
    a, t0, rows, maps = Arena("arran", int(seed), supply=Supply(thick=1.0), seedlings=("hill", "hold")), time.time(), [], {}
    with np.load(BOGS / f"arran-bog-{bog}.npz") as z:
        wet = z["bog"] >= 0.5
    left, warm = np.zeros(a.dry.shape), a.plants.tas.mean(-1)  # the start of 133: whole cells of the warmer half by lot
    left.flat[np.random.default_rng([a.seed, 8]).choice(np.flatnonzero(a.dry & (warm >= np.median(warm[a.dry]))), round(WOOD * a.dry.sum()), replace=False)] = 1
    a.wood.state = dict(a.wood.state) | {k: v * left.reshape(left.shape + (1,) * (v.ndim - 2)).astype(v.dtype) for k in ("n", "slow") for v in [a.wood.state[k]]}
    for k, v in (("water_depth", PEAT), ("base_status", 0.1)):
        was = np.array(a.wood.ground.now[k])
        was[wet] = np.minimum(was[wet], v)
        a.wood.ground.now[k] = was
    a.wood, a.holds = Singles(a.wood, "low", "hill", "hold", WET), False
    a.wood.liked[a.wood.taxa.index("pine")] = 0.4
    a.greet()
    a.plants.settled()
    a.plants.bar_bracken(wet)
    h = a.herd = Herd(a.plants.land, a.plants.standing(), a.seed, species=a.body)
    founders(h, round(START * a.km2), seed=a.seed)
    before, wolves, there = None, None, np.zeros(a.dry.shape)
    for y in range(int(years)):
        if arm != "none" and y == ARRIVE:
            wolves = Wolves(h, seed=a.seed, ways=Ways(**APPETITE[arm]), closed=True)
        had, lived, prime = sum(wolves.took.values()) if wolves else 0, [], None
        for m in range(12):
            if m == 10:
                who, adult = h.a["ident"], (h.a["sex"] == 0) & (h.years >= 2)
                if before is not None and len(before):
                    prime = float(np.isin(before, who).mean())
                before = who[adult & (h.years < 9)]
                october, fat, kg = h.n / a.km2, float(100 * h.fat_share[adult].mean()) if adult.any() else None, float(h.kg[adult].mean()) if adult.any() else None
            there += np.bincount(h.a["cell"], minlength=there.size).reshape(there.shape) if h.n else 0
            a.month(first=wolves.month if wolves else None)
            lived.append(wolves.n if wolves else 0)
        killed = sum(wolves.took.values()) - had if wolves else 0
        rows.append(dict(year=y + 1, deer=october, wolves=lived[-1], packs=len(wolves.packs) if wolves else 0, killed=killed, each=killed / np.mean(lived) if sum(lived) else None, fed=wolves.fed if wolves and wolves.n else None, prime=prime, fat=fat, kg=kg))
        if y in (0, 1, 4) or y % 20 == 19 or y == int(years) - 1:
            stems, _, tall = a.stems
            over, crowns = np.where(tall >= 2, stems, 0).sum(-1), a.wood.shade()[1]
            rows[-1] |= dict(over=over[a.dry].mean(0).round(2).tolist(), over_bog=over[a.dry & wet].mean(0).round(2).tolist(), wooded=float((crowns[a.dry] >= 0.5).mean()), crowns=float(crowns[a.dry].mean()), full=float(a.wood._now()["full"]))
            maps |= {f"crowns/{y + 1}": crowns.astype("f4"), f"stems/{y + 1}": over.astype("f4"), f"deer/{y + 1}": (there / 12 / (1 if y < 20 else 20) / (h.ha / 100)).astype("f4")}
            there[:] = 0
            r, end = rows[-1], OUT / f"{bog}-{arm}-{seed}"
            print(f"arran {bog} bog, wolves {arm}, seed {seed}, year {y + 1}: deer {r['deer']:.1f} per km2, wolves {r['wolves']} in {r['packs']}, killed {killed}, prime hinds {prime or 0:.2f}, over 2 m {sum(r['over']):.0f} per ha, wooded {r['wooded']:.3f}, no place left {r['full']:.3f}, {time.time() - t0:.0f} s", flush=True)
            end.with_suffix(".json").write_text(json.dumps(dict(taxa=a.wood.taxa, bog=bog, arm=arm, seed=int(seed), versions=a.head["versions"], lived_by=os.environ.get("WEALD"), rows=rows)))
            np.savez_compressed(end.with_suffix(".npz"), dry=a.dry, bog=wet, **maps)


def tell():
    print("| bog | wolves | seed | years lived | wolves gone in year | wolves, years 101 on | packs | deer per km2, years 101 on | killed a wolf a year | of the deer a year | prime hinds | hinds' fat % | over 2 m a ha, year 100 | last year | land wooded, year 100 | last year | first kinds |\n|" + "---|" * 17)
    for bog in GROWN:
        for arm in ARMS:
            for p in sorted(OUT.glob(f"{bog}-{arm}-[0-9].json")):
                g = json.loads(p.read_text())
                r = g["rows"]
                late = r[100:] or r[len(r) // 2 :]
                m = lambda k, late=late: float(np.mean([x[k] for x in late if x[k] is not None] or [np.nan]))  # noqa: E731
                gone = next((x["year"] for x in r[ARRIVE:] if not x["wolves"]), "never") if arm != "none" else ""
                told = [x for x in r if "over" in x]
                mid = min(told, key=lambda x: abs(x["year"] - 100))
                top = ", ".join(f"{g['taxa'][i]} {told[-1]['over'][i]:.0f}" for i in np.argsort(told[-1]["over"])[::-1][:4])
                print(f"| {bog} | {arm} | {g['seed']} | {len(r)} | {gone} | {m('wolves'):.1f} | {m('packs'):.1f} | {m('deer'):.1f} | {m('each'):.0f} | {m('killed') / max(m('deer') * 430, 1):.3f} | {m('prime'):.2f} | {m('fat'):.1f} | {sum(mid['over']):.0f} | {sum(told[-1]['over']):.0f} | {mid['wooded']:.3f} | {told[-1]['wooded']:.3f} | {top} |")
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    bogs_run = [b for b in GROWN if list(OUT.glob(f"{b}-*-1.npz"))]
    fig, ax = plt.subplots(2 * len(bogs_run), 3, figsize=(9, 13 * len(bogs_run)), squeeze=False)
    for b, bog in enumerate(bogs_run):
        for c, arm in enumerate(ARMS):
            p = OUT / f"{bog}-{arm}-1.npz"
            if not p.exists():
                continue
            with np.load(p) as z:
                last = max(int(k.split("/")[1]) for k in z.files if "/" in k)
                show = lambda v, z=z: np.where(z["dry"], v, np.nan)  # noqa: E731
                for row, v, cmap, top, what in ((2 * b, z[f"crowns/{last}"], "Greens", 1, "share under crowns"), (2 * b + 1, z[f"deer/{last}"], "Oranges", 40, "deer per km2, last 20 years")):
                    im = ax[row, c].imshow(show(v), cmap=cmap, vmin=0, vmax=top)
                    ax[row, c].set_title(f"wolves: {arm}, {bog} bog\n{what}, year {last}", fontsize=8)
                    ax[row, c].axis("off")
                    fig.colorbar(im, ax=ax[row, c], shrink=0.5)
    fig.tight_layout()
    fig.savefig(OUT / "maps.png", dpi=110)


if __name__ == "__main__":
    {"bogs": bogs, "run": run, "tell": tell}[sys.argv[1]](*sys.argv[2:])
