"""Numbers of deer across the ranges, from the saved runs. Each over the same years: food runs 25 to 49, animal runs 20 to 39."""
import glob
import os

import numpy as np

for pre, lo, hi in (("", 25, 50), ("a_", 20, 40)):
    print("run", "deer", "calves' winter", "prime hinds", "older hinds with calf", sep="\t")
    for f in sorted(glob.glob("out/*.npz")):
        k = os.path.basename(f)[:-4]
        if k.startswith("a_") != bool(pre) or not pre and k.split("_")[0] not in ("century", "seed1", "seed2", "cells250", "grass", "cover", "half", "dead", "pick", "heath", "wet", "wood"):
            continue
        z = np.load(f, allow_pickle=True)
        n, r = z["n"], slice(lo, hi)
        if len(n) < hi:
            print(k, f"died out after {len(n)} years", sep="\t")
        else:
            print(k, f"{n[r].mean():.0f}", *(f"{np.nanmean(z[q][r]):.2f}" for q in ("winter_f", "prime_f", "dams4")), sep="\t")
