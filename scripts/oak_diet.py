"""Woody food against grass, by dry weight, in an oak wood in autumn and winter: stomachs at Arc-en-Barrois, the year without acorns (Picard and others 1991, table II, by the librarian), beside ours (docs/predictions.md 109).
WINTER=1 SUPPLY=... uv run python scripts/oak_diet.py OUT.npy BODY,BODY.. [CROWNS]  |  oak_diet.py tell OUT.npy ..."""

import sys
from itertools import product

import numpy as np
from wood_diet import months

MIXES, GROUNDS = (0.6, 1.0), ((300, 50), (300, 200), (800, 50), (800, 200))
# per cent of wild food, 20 October to 17 December, to 20 January, after it: grass and sedge; twigs; leaf-stalks, ivy and bramble
REAL = np.array([[28.8, 14.7, 18.0], [43.3, 17.9, 11.6], [33.7, 48.3, 14.9]])
PART = np.zeros((3, 12))
PART[0, [9, 10, 11]], PART[1, [11, 0]], PART[2, [0, 1]] = (11 / 31, 1, 17 / 31), (14 / 31, 20 / 31), (11 / 31, 1)  # the last to the end of February

if sys.argv[1] == "tell":
    low, high = REAL[:, 1] / REAL[:, :2].sum(1), REAL[:, 1:].sum(1) / REAL.sum(1)
    print("real, twigs alone", low.round(2), "; with leaf-stalks, ivy and bramble", high.round(2))
    for o in sys.argv[2:]:
        R = np.load(o)
        for m in MIXES:
            v = np.array([np.median(R[(R[:, 1] == m) & (R[:, 2] == f) & (R[:, 3] == b)][:, 4:], 0) for f, b in GROUNDS])
            print(o, "mix", m, "; ".join(f"floor {f} browse {b}: " + " ".join(f"{x:.2f}" for x in q) for (f, b), q in zip(GROUNDS, v)), "| mean of grounds", v.mean(0).round(2))
else:
    rows = []
    crowns = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8
    for b, m, (f, w) in product(map(int, sys.argv[2].split(",")), MIXES, GROUNDS):
        ate = PART @ months(b, f, w, heath=0.0, crowns=crowns, per_km2=7.5, mix=m)[0]
        rows.append([b, m, f, w, *(ate[:, 3] / ate[:, [0, 1, 3]].sum(1))])
    np.save(sys.argv[1], np.array(rows))
