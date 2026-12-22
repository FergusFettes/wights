"""Read yearly numbers off Coulson et al. 2004 fig. 1 (image cut at 1985) into data/rum_counts_building.csv."""
import csv
import numpy as np
from PIL import Image
D = "data/raw/coulson2004/early"
# panel: file, pixel rows of two axis labels' ticks, their values
PANELS = {"all": (0, (35, 450), (1085, 100)), "female": (1, (78, 300), (978, 100)), "male": (2, (123, 180), (1325, 20))}
X0, STEP = 236, 54.0  # pixel column of 1974, pixels per year, from the bends in the outline
out = {}
for k, (i, (r1, v1), (r2, v2)) in PANELS.items():
    im = np.asarray(Image.open(f"{D}{i}.png")) > 128
    for n in range(12):
        x = int(X0 + STEP * n)
        x = max(x, 272)
        col = im[int(r1) + 60 if n == 0 else 0 : 1400, x - 1 : x + 2].all(1)
        run = np.convolve(col, np.ones(5), "valid")
        off = int(r1) + 60 if n == 0 else 0
        r = np.flatnonzero(run >= 5)
        r = r[(r + off) > 100][0] + off
        out.setdefault(1974 + n, {})[k] = round(v1 + (r - r1) * (v2 - v1) / (r2 - r1))
with open("data/rum_counts_building.csv", "w") as f:
    w = csv.writer(f); w.writerow(["year", "all", "female", "male"])
    for y, v in out.items(): w.writerow([y, v["all"], v["female"], v["male"]]); print(y, v, v["female"] + v["male"])
