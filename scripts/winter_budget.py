"""What Rum's hinds must have eaten in winter, from the weight they lost (Mitchell 1976, by month; docs/predictions.md 90): uv run python scripts/winter_budget.py"""

import csv
import os
from pathlib import Path

import numpy as np

from wights import RED_DEER as S

F = Path(os.environ.get("REPORTS", "reports")) / "library/red-deer-hinds-by-month.csv"
v = {(r["class"], r["item"], r["period"]): float(r["mean"]) for r in csv.DictReader(open(F)) if r["mean"]}
DAYS = 165  # mid November to the end of April
for c in ("milk hind", "yeld hind"):
    w = np.mean([v[c, "live_weight_less_blood_kg", p] for p in ("Nov", "Feb", "Mar", "Apr/May")])
    lost = {i: v[c, i, "Nov"] - v[c, i, "Apr/May"] for i in ("dressed_carcase_kg", "kidney_fat_g")}
    for fat in (0.1, 0.6):  # share of the carcase lost that was fat: not given
        mj = lost["dressed_carcase_kg"] * (fat * S.fat_j + (1 - fat) * S.lean_j) + 3 * lost["kidney_fat_g"] / 1000 * S.fat_j  # all fat within, three times that at the kidney: assumed
        body = mj * S.body_worth / DAYS / w**0.75
        food = S.keep_winter - body
        print(f"{c}, {w:.0f} kg: carcase lost {lost['dressed_carcase_kg']:.1f} kg, {fat:.0%} fat: body gave {body:.3f} of {S.keep_winter} MJ per kg^0.75 a day, food {food:.2f} or more; at 55 g dry a day it was {food / (55 * 0.93e-3 * S.me):.2f} digestible, at 65 g {food / (65 * 0.93e-3 * S.me):.2f}")
