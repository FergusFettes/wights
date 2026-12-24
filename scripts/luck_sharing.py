"""How far the growing seasons of Britain go together, from the Met Office's record (HadUK-Grid, 5 km, Open Government Licence). Run with wold's own Python:
<wold>/.venv/bin/python scripts/luck_sharing.py HADUK OUT.npz     HADUK: folder with tas/ and rainfall/
April to September each year, 1884 on: warmth over 4 degrees and rain, each less its ten years' running mean, over its own spread. Saves them with their places in km east and km south of 1230 km north."""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import h5py
import numpy as np

FIRST, LAST = 1884, 2025


def season(folder, name, year):
    with h5py.File(Path(folder) / name / f"{name}_hadukgrid_uk_5km_mon_{year}01-{year}12.nc") as f:
        a = f[name][3:9].astype(float)
        e, n = f["projection_x_coordinate"][:], f["projection_y_coordinate"][:]
    a = np.where(np.abs(a) < 1e10, a, np.nan)
    return e, n, (np.maximum(a - 4, 0) if name == "tas" else a).sum(0)


def odd(a):
    """Each year against the ten either side of it, in units of the place's own spread."""
    k = np.arange(len(a))
    a = np.stack([a[t] - a[(abs(k - t) <= 5) & (k != t)].mean(0) for t in k])
    return (a - a.mean(0)) / a.std(0)


if __name__ == "__main__":
    out = {}
    for name in ("tas", "rainfall"):
        got = [season(sys.argv[1], name, y) for y in range(FIRST, LAST + 1)]
        e, n = got[0][:2]
        out[name] = np.stack([g[2] for g in got])
    land = np.isfinite(out["tas"]).all(0) & np.isfinite(out["rainfall"]).all(0)
    r, c = np.nonzero(land)
    x, y = e[c] / 1000, 1230 - n[r] / 1000
    z = {k: odd(v[:, land]) for k, v in out.items()}
    np.savez_compressed(sys.argv[2], x=x.astype("f4"), y=y.astype("f4"), **{k: v.astype("f4") for k, v in z.items()})
    print(f"{LAST - FIRST + 1} years, {len(x):,} places; warmth and rain of a season go together by {(z['tas'] * z['rainfall']).mean():+.2f}")
    k = np.random.default_rng(0).choice(len(x), 1500, replace=False)
    far = np.hypot(*(np.subtract.outer(a[k], a[k]) for a in (x, y)))
    for name, v in z.items():
        q = (v[:, k].T @ v[:, k]) / len(v)
        print(f"{name:9s} alike at km " + ", ".join(f"{a}-{b}: {q[(far >= a) & (far < b)].mean():.2f}" for a, b in ((1, 20), (20, 60), (60, 120), (120, 240), (240, 400), (400, 600), (600, 1100))) + f"; the whole land's mean has {v.mean(1).std():.2f} of one place's spread")
