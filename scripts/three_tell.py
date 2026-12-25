"""Rum's open years with the flat calf rate and the biting put right, apart and together (docs/predictions.md 81): python scripts/three_tell.py BODY..., after checks/rum.py has run them."""

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "checks"))
from rum import path, runs

R = {k: np.array([float(r[k]) for r in csv.DictReader(open("checks/data/rum_rates_building.csv"))]) for k in ("calf_winter_f", "calf_winter_m")}
YEAR1 = np.mean([R["calf_winter_f"], R["calf_winter_m"]], 0)[:11]
print(f"Rum: a year old of those born, mean {YEAR1.mean():.2f}, worst {YEAR1.min():.2f}; hinds ten years on x2.22 (1985 over 1974); prime hinds worst winter 0.92")
draws = [int(a) for a in sys.argv[1:] if a.isdigit()]
for body in [a for a in sys.argv[1:] if not a.isdigit()]:
    d = [q for q in (draws or runs.__defaults__[0]) if path(body, q).exists()]
    r = runs(body, d)
    n, lost, c = r["n"], r["lost"], r["calves"]
    alive = 1 - lost.sum(2) / np.maximum(n.sum(2), 1)
    prime = 1 - lost[:, :, 0, 2] / np.maximum(n[:, :, 0, 2], 1)
    ones = c[:, :, 1].sum(-1) / np.maximum(c[:, :, 0].sum(-1), 1)
    q = lambda x: f"{np.median(x):.2f} ({x.min():.2f} to {x.max():.2f})"  # noqa: E731
    km = n[..., 1:].sum((2, 3)) / 25
    october = n[:, 1:, :, 0].sum(-1) / np.maximum(c[:, 1:, 0].sum(-1), 1)
    print(f"{body}: born 1977 to 1984, a year old {q(ones[:, 3:].mean(1))}, Rum {YEAR1[3:].mean():.3f}; born and alive in October, all years {q(october.mean(1))}, born 1975 and 1976 {q(october[:, :2].mean(1))}")
    print(f"{body} [{len(d)}]: a year old, mean of years {q(ones[:, 1:].mean(1))}; winter alone {q(np.median(alive[:, 1:, 0], 1))}, first three winters {q(alive[:, 1:4, 0].mean(1))}; prime hinds worst winter {q(prime.min(1))}; hinds x{q(r['hinds'][:, 10] / r['hinds'][:, 0])}; deer over a year a km2, all years {q(km.mean(1))}, last {q(km[:, -1])}")
