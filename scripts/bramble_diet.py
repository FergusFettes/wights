"""Woody food in winter with and without bramble as browse at its own worth (docs/predictions.md 121): uv run python scripts/bramble_diet.py OUT BODY,BODY..  |  tell OUT.."""

import json
import os
import sys

import numpy as np

from wights import standin

if sys.argv[1] == "tell":
    R = np.concatenate([np.load(f) for f in sys.argv[2:]])
    for bare in (0, 1):
        for bramble in (0, 1):
            v = np.median(R[(R[:, 1] == bare) & (R[:, 2] == bramble)][:, 3:], 0)
            print(f"bare {bare}, bramble {bramble}: oak wood, three spells " + " ".join(f"{x:.2f}" for x in v[:3]) + f"; Poland, no snow: grass {v[3]:.2f}, dwarf shrubs {v[4]:.2f}, browse {v[5]:.2f}")
    sys.exit()

os.environ["WINTER"] = "1"
from wood_diet import months  # noqa: E402

TWIG = standin.DIGEST[3].copy()
PART = np.zeros((3, 12))  # as oak_diet.py
PART[0, [9, 10, 11]], PART[1, [11, 0]], PART[2, [0, 1]] = (11 / 31, 1, 17 / 31), (14 / 31, 20 / 31), (11 / 31, 1)
rows = []
for body in map(int, sys.argv[2].split(",")):
    for bare in (0, 1):
        for bramble in (0, 1):
            standin.DIGEST[3] = np.maximum(TWIG, 0.48) if bramble else TWIG
            browse = 1900 if bramble else 200
            os.environ["SUPPLY"] = json.dumps(dict(stand=1, thick=1, bare=bare))
            a = PART @ months(body, 800, browse, heath=0.0, crowns=0.8, per_km2=7.5, mix=0.6)[0]
            os.environ["SUPPLY"] = json.dumps(dict(stand=1, thick=1, bare=bare, berry=325))
            p = months(body, 800, browse, mix=0.6, years=(1, 2))[0][[11, 0, 1]].sum(0)
            p /= p.sum()
            rows.append([body, bare, bramble, *(a[:, 3] / a[:, [0, 1, 3]].sum(1)), p[0] + p[1], p[2], p[3]])
np.save(sys.argv[1], np.array(rows))
