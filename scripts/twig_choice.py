"""Twig a deer eats in a wood by how readily it takes live grass in winter (docs/predictions.md 118): uv run python scripts/twig_choice.py BODY,BODY..; writes out/twig118_<first>.npy"""

import sys, os, json

sys.path.insert(0, "scripts")
b = [int(x) for x in sys.argv[1].split(",")]
os.environ.update(WINTER="1", SUPPLY='{"stand":1,"thick":1}')
import numpy as np
from wood_diet import months
from joint import build, draws, winter

R = []
for body in b:
    s0 = winter(*build(draws()[body]))[0]
    for sd in (0, 200, 300):
        for w in (1.5, 3.0, 10.0):
            os.environ["SPECIES"] = json.dumps(
                dict(sward=w, grow_m=0.52, grow=0.75 * s0.grow, frail=0.47 * s0.frail)
            )
            a, n = months(body, 800, 200, mix=0.6, years=(1, 2), seed=body % 5 + sd)
            R.append(
                (
                    body,
                    sd,
                    w,
                    a[:, 3].sum() / 2 / 9 / n if n else np.nan,
                    a[[11, 0, 1], 3].sum() / a[[11, 0, 1]].sum(),
                    a[:, 3].sum() / a.sum(),
                    n,
                )
            )
np.save(f"out/twig118_{b[0]}.npy", np.array(R))
