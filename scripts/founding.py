"""Chance that a small group with nobody joining lives fifty years from now, by what it is made of, from the runs of scripts/first_fifty.py (docs/founding.md).
Each herd counts once a row, at the first November it is so made. scripts/founding.py NAME"""

import sys
from pathlib import Path

import numpy as np

v = np.concatenate([np.load(f)["out"] for f in Path("out/fifty").glob(f"{sys.argv[1]}[ab]_*.npz")], 1).reshape(-1, 51, 4)
n, hinds, stags, _ = np.moveaxis(v, -1, 0)
last = n[:, -1] > 0


def row(name, at):
    who = at.any(1)
    k, m = last[who].sum(), who.sum()
    if m:
        lo, hi = np.percentile(np.random.default_rng(0).beta(k + 0.5, m - k + 0.5, 100_000), [2.5, 97.5])
        print(f"| {name} | {m} | {k} | {(k + 0.5) / (m + 1):.2f} | {lo:.2f} to {hi:.2f} |")


print("| grown hinds, grown stags, young | herds | lasted | chance | 95 % range |\n|---|---|---|---|---|")
young = n - hinds - stags
for hl, hh, h in ((1, 1, "1 hind"), (2, 2, "2 hinds"), (3, 5, "3 to 5 hinds"), (6, 12, "6 to 12 hinds")):
    for s, sn in ((0, "no stag"), (1, "a stag or more")):
        for y, yn in ((0, "no young"), (1, "young")):
            row(f"{h}, {sn}, {yn}", (hinds >= hl) & (hinds <= hh) & ((stags > 0) == s) & ((young > 0) == y))
row("no hind, young", (hinds == 0) & (young > 0))
row("no hind, stags only", (hinds == 0) & (young == 0) & (stags > 0))
row("21 to 50 deer", (n >= 21) & (n <= 50))
