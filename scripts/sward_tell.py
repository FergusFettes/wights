"""Rum's open years with live grass bitten out of the whole stand (docs/predictions.md 88): uv run python scripts/sward_tell.py DIR; DIR holds box_go.py's BODY_DRAW.npz"""

import csv
import sys
from pathlib import Path

import numpy as np

D = Path(sys.argv[1])
rum = [{k: float(r[k]) for k in ("calf_winter_f", "calf_winter_m")} for r in csv.DictReader(open("checks/data/rum_rates_building.csv"))][:11]
print(f"Rum: a year old of those born {np.mean([list(r.values()) for r in rum]):.2f}; winter alone, first three 0.87; prime hinds' worst winter 0.92; hinds over ten years x2.22")
bodies = sorted({p.stem.rsplit("_", 1)[0] for p in D.glob("*.npz")})
draws = sorted(set.intersection(*({int(p.stem.rsplit("_", 1)[1]) for p in D.glob(f"{b}_*.npz")} for b in bodies)))
print(len(draws), "bodies:", *draws)
told = {}
for b in bodies:
    z = [np.load(D / f"{b}_{d}.npz") for d in draws]
    n, lost, hinds, bred, calves = (np.array([q[k] for q in z]) for k in ("n", "lost", "hinds", "bred", "calves"))
    alive = 1 - lost.sum(2) / np.maximum(n.sum(2), 1)
    prime = 1 - lost[:, :, 0, 2] / np.maximum(n[:, :, 0, 2], 1)
    grown = n[..., 1:].sum((2, 3)) / 25
    told[b] = v = {
        "a year old": (calves[:, 1:, 1].sum(-1) / np.maximum(calves[:, 1:, 0].sum(-1), 1)).mean(1),
        "winter alone": alive[:, 1:4, 0].mean(1),  # the herd is put down without calves in 1974
        "prime worst": prime.min(1),
        "hinds x": hinds[:, -1] / hinds[:, 0],
        "grown first": grown[:, 0],
        "grown last": grown[:, -1],
        "milk calving": bred[:, :, 1].sum(1) / np.maximum(bred[:, :, 0].sum(1), 1),
        "yeld calving": bred[:, :, 3].sum(1) / np.maximum(bred[:, :, 2].sum(1), 1),
    }
    print(b, "; ".join(f"{k} {np.median(x):.2f} ({x.min():.2f} to {x.max():.2f})" for k, x in v.items()))
base = told[bodies[0]]["hinds x"]
for b in bodies[1:]:
    print(b, "more hinds at the end than", bodies[0], "in", int((told[b]["hinds x"] > base).sum()), "of", len(draws))
