"""Rum's open years with trips and without, same draws and seeds (docs/predictions.md 33).

uv run python scripts/rum_trips.py PART     10 draws, PART 0 to 3, out/rum_trips_<PART>.npz
uv run python scripts/rum_trips.py tell"""

import sys

import numpy as np
from joint import build, draws, run, tiree

from wights import TRIPS

NAMES = ("deer", "hinds", "winter calves alive", "prime hinds alive", "heather in winter", "calving over 3", "calving at 3", "hind kg in October", "prime stags alive")

if __name__ == "__main__":
    if sys.argv[1] != "tell":
        part, D, w = int(sys.argv[1]), draws(), tiree()
        out = []
        for i in range(part * 10, part * 10 + 10):
            s, p = build(D[i])
            out.append([run(k, p, 11, 430, first=12 * 1974 + 5, seed=i % 5, weather=w) for k in (s._replace(**TRIPS["off"]), s._replace(**TRIPS["middle"]))])
        np.savez(f"out/rum_trips_{part}.npz", out=out)
    else:
        z = np.concatenate([np.load(f"out/rum_trips_{p}.npz")["out"] for p in range(4)])
        print(len(z), "draws; died out, without and with trips:", (z[:, :, :, 0].min(2) == 0).sum(0))
        for k, name in enumerate(NAMES):
            a = np.nanmean(z[:, :, :, k], 2)
            d = a[:, 1] / a[:, 0] - 1 if k in (0, 1, 7) else a[:, 1] - a[:, 0]
            print(f"{name:22s} without {np.nanmedian(a[:, 0]):.3f}, with {np.nanmedian(a[:, 1]):.3f}; change in the same draw, 10 50 90 %: {np.round(np.nanpercentile(d, (10, 50, 90)), 3)} {'of itself' if k in (0, 1, 7) else ''}")
