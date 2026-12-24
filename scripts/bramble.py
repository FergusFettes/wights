"""Bramble as browse beside the trees (docs/predictions.md 91): python scripts/bramble.py run BOX BODY ... -> out/bramble/BOX.npz | tell"""

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from floor import COLS, box, held, rows

from wights import browse

OUT = Path("out/bramble")
BRAMBLE = (0, 300, 1000)  # kg per ha a year within reach, of ground under crowns


def one(name, job):
    body, deer, kg = job
    kinds, crowns, on, floor = box(name, 400)
    on = np.concatenate([on, (kg * crowns * kinds.sum(-1))[..., None]], -1)
    out = held(body, 0.6, deer, 7, kinds, crowns, on, floor)
    trees = on[..., :-1].sum(-1).mean()
    return [(*r, kg, trees) for r in rows(body, 0.6, deer, 400, 7, kinds, crowns, on, floor, out)]


def tell():
    for f in sorted(OUT.glob("*.npz")):
        R = np.load(f)["rows"]
        z = {k: R[:, i] for i, k in enumerate((*COLS, "bramble", "trees"))}
        for d, kg in product(np.unique(z["deer"]), BRAMBLE):
            fine, over, lone, capped, gone = [], [], [], [], 0
            for b in np.unique(z["body"]):
                y = {k: v[(z["body"] == b) & (z["deer"] == d) & (z["bramble"] == kg)] for k, v in z.items()}
                if y["stood"][0] < d / 2:
                    gone += 1
                    continue
                s = browse.taken(y["stood"], y["offer"], y["crowns"], y["floor"], y["grass"], y["round"], (0.70, *browse.HELD["middle"][1:]))
                lid = browse.taken(y["stood"], browse.counted(y["offer"] - y["bramble"] * y["crowns"], y["bramble"] * y["crowns"]), y["crowns"], y["floor"], y["grass"], y["round"], (0.70, *browse.HELD["middle"][1:]))
                capped.append((lid * y["land"]).sum() / (y["eaten"] * y["land"]).sum())
                e, t = (y["eaten"] * y["land"]).sum(), (s * y["land"]).sum()
                fine.append(e / y["land"].sum() * 100 / y["stood"][0])
                over.append(t / e)
                lone.append((y["eaten"] * y["land"]).sum() / (y["offer"] * y["land"]).sum())
            print(f"{f.stem} {d:.0f} deer, bramble {kg}: {gone} bodies gone; browse a deer a year {np.median(fine):.0f} kg ({min(fine):.0f} to {max(fine):.0f}); share of offer {np.median(lone):.3f}; rule at mix 0.6 over fine {np.median(over):.2f}, bramble counted to {browse.PLENTY:.0f} kg {np.median(capped):.2f}")


if __name__ == "__main__":
    if sys.argv[1] == "tell":
        tell()
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        jobs = list(product(map(int, sys.argv[3:]), (2, 5), BRAMBLE))
        with ProcessPoolExecutor(int(os.environ.get("NUMBA_NUM_THREADS", 4))) as pool:
            got = [r for x in pool.map(partial(one, sys.argv[2]), jobs) for r in x]
        np.savez(OUT / f"{sys.argv[2]}.npz", rows=np.array(got))
