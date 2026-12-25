"""grow and grow_m by the weights of shot deer (docs/predictions.md 104): python scripts/age_fit.py, after by_age.py's runs in out/age: base, grow.7 and fit_<grow>_<grow_m>"""

from pathlib import Path

import numpy as np
from by_age import HIND, STAG

got = []
for d in sorted(Path("out/age").glob("*")):
    g, m = {"base": (1.0, 1.0), "grow.7": (0.7, 1.0)}.get(d.name) or map(float, d.name.split("_")[1:])
    k = sum(np.load(f)["kg"][5:] for f in sorted(d.glob("*.npz"))).sum(0)
    w = np.log(np.maximum(k[..., 0], 1e-9) / np.maximum(k[..., 1], 1))
    got.append((g, g * m, w[0, 1:] - np.log(HIND), w[2, 1:] - np.log(STAG), len(list(d.glob("*.npz")))))
print("runs a point:", {n for *_, n in got})
for name, at, col in (("grow", 0, 2), ("grow x grow_m", 1, 3)):
    x = np.array([r[at] for r in got])
    grid = np.unique(x)
    y = np.array([np.mean([r[col] for r in got if r[at] == v], 0) for v in grid])
    fine = np.linspace(grid[0], grid[-1], 400)
    off = np.array([[np.interp(v, grid, c) for c in y.T] for v in fine])
    rms = np.sqrt((off**2).mean(1))
    i = rms.argmin()
    near = fine[rms < rms[i] + 0.005]
    print(f"{name}: {fine[i]:.2f}, off {rms[i]:.3f} (log, root mean square); within 0.005 from {near[0]:.2f} to {near[-1]:.2f}; by age, %", np.round(100 * np.expm1(off[i])).astype(int), "| at each run:", dict(zip(np.round(grid, 2).tolist(), np.round(np.sqrt((y**2).mean(1)), 3).tolist())))
