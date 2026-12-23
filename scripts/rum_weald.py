"""Deer on weald's plants: Rum's open years with Tiree's weather, and a hundred years (docs/predictions.md 45). The draws of scripts/joint.py; their plant numbers are not used, weald has its own.
uv run --with "weald @ git+file://weald@e6bec75" python scripts/rum_weald.py FROM TO     out/rum_weald/<draw>.npz
uv run python scripts/rum_weald.py tell"""

import sys
from pathlib import Path

import numpy as np
from joint import NAMES, build, draws, run, tiree

from wights.standin import AIR

SEEN, HINDS = np.loadtxt("data/rum_counts_building.csv", delimiter=",", skiprows=1)[:, 1:3].T

if __name__ == "__main__":
    Path("out/rum_weald").mkdir(parents=True, exist_ok=True)
    if sys.argv[1] != "tell":
        from wights.wealdplants import WealdPlants

        D, w = draws(), tiree()
        w |= {(1986, m): AIR[m] for m in range(12)}  # after the count of June 1985; that year is left out below but for its count
        for i in range(int(sys.argv[1]), int(sys.argv[2])):
            s, p = build(D[i])
            rum = run(s, p, 12, 430, first=12 * 1974 + 5, seed=i % 5, weather=w, ground=WealdPlants)
            long = run(s, p, 100, 430, seed=i % 5, ground=WealdPlants)
            np.savez(f"out/rum_weald/{i}.npz", rum=rum, long=long)
    else:
        files = sorted(Path("out/rum_weald").glob("*.npz"), key=lambda p: int(p.stem))
        ids, z = [int(p.stem) for p in files], [np.load(p) for p in files]
        rum, long = (np.array([q[k] for q in z]) for k in ("rum", "long"))
        n = rum[:, :, 0] / rum[:, :1, 0]
        gone, km = long[:, -1, 0] == 0, 25.0
        q = lambda v: np.round(np.nanquantile(v, (0.1, 0.5, 0.9)), 2)  # noqa: E731
        print(f"{len(z)} draws. Rum: count in 1985 over 1974, 10 50 90 %: {q(n[:, -1])}, seen {SEEN[-1] / SEEN[0]:.2f}; highest over lowest {q(n.max(1) / np.maximum(n.min(1), 1e-9))}, seen {SEEN.max() / SEEN.min():.2f}; died out {(n[:, -1] == 0).sum()}")
        h = rum[:, :, 1] / np.maximum(rum[:, :1, 1], 1)
        print(f"  hinds, 1985 over 1974 {q(h[:, -1])}, seen {HINDS[-1] / HINDS[0]:.2f}; worst year's fall {q((rum[:, 1:, 1] / np.maximum(rum[:, :-1, 1], 1)).min(1))}, seen {(HINDS[1:] / HINDS[:-1]).min():.2f}")
        print("  hinds that calved, over 3:", q(np.nanmean(rum[:, :11, 5], 1)), "; calves through winter:", q(np.nanmean(rum[:, :11, 2], 1)), "; heather in winter:", q(np.nanmean(rum[:, :11, 4], 1)))
        late = long[~gone, 20:, 0]
        s = np.array([np.median([v[i : i + 12].max() / max(v[i : i + 12].min(), 1) for i in range(len(v) - 11)]) for v in late])
        print(f"100 years: died out {gone.sum()}; living, deer per km2 {q(np.median(late, 1) / km)}; swing within 12 counts {q(s)}; heather in winter {q(np.nanmean(long[~gone, 20:, 4], 1))}")
        D = draws()[ids]
        rank = lambda v: np.argsort(np.argsort(v)).astype(float)  # noqa: E731
        c = [np.corrcoef(rank(D[:, k]), rank(np.where(gone, 0, np.nanmedian(long[:, 20:, 0], 1))))[0, 1] for k in range(len(NAMES))]
        print("  what goes with more deer, rank correlation:", ", ".join(f"{NAMES[k]} {c[k]:+.2f}" for k in np.argsort(-np.abs(c))[:7]))
