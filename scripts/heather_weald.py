"""The 17 draws that breed like red deer, with weald's heather as it is and as measured (docs/predictions.md 47): out/heather/<arm>_<draw>.npz
uv run --with "weald @ git+https://github.com/FergusFettes/weald@fdb8344" python scripts/heather_weald.py plain|measured DRAW..."""

import sys
from functools import partial
from pathlib import Path

import numpy as np
from joint import build, draws, run, tiree

from wights.standin import AIR
from wights.wealdplants import HEATHER, WealdPlants

GOOD = (0, 3, 5, 6, 8, 11, 12, 13, 18, 20, 22, 23, 27, 31, 32, 35, 39)
if __name__ == "__main__":
    Path("out/heather").mkdir(parents=True, exist_ok=True)
    arm, D, w = sys.argv[1], draws(), tiree()
    w |= {(1986, m): AIR[m] for m in range(12)}  # after the last count
    ground = partial(WealdPlants, traits=HEATHER if arm == "measured" else None)
    for i in map(int, sys.argv[2:]):
        s, p = build(D[i])
        out = {"rum": run(s, p, 12, 430, first=12 * 1974 + 5, seed=i % 5, weather=w, ground=ground, females=88 / 206)}
        if arm == "measured":
            out["long"] = run(s, p, 100, 430, seed=i % 5, ground=ground)
        np.savez(f"out/heather/{arm}_{i}.npz", **out)
