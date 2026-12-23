"""Whether a few deer put on empty ground found a herd with nobody joining them (docs/predictions.md 42).
uv run python scripts/few.py PASTURE KIND FROM TO     out/few/<PASTURE>_<KIND>_<FROM>.npz
uv run python scripts/few.py tell"""

import sys
from pathlib import Path

import numpy as np
from joint import build, draws

from wights import RED_DEER, Herd
from wights.standin import Square, Supply

# sex, age in years (0: drawn from 2 to 10)
KINDS = {
    "stag": [(1, 0)],
    "hind": [(0, 0)],
    "hind+calf": [(0, 0), (None, 0.4)],
    "hind+calf+yearling": [(0, 0), (None, 0.4), (None, 1.4)],
    "two-hinds": [(0, 0), (0, 0)],
    "hind+stag": [(0, 0), (1, 0)],
    "family": [(0, 0), (0, 0), (None, 0.4), (None, 1.4), (None, 1.4)],
}
KG = ([0.4, 1.4, 2.4, 3.4, 5.4], [35, 51, 67, 72, 76], [38, 54, 70, 95, 117])


def live(pasture, kind, seed, years=50):
    species, supply = (RED_DEER, Supply(vary_growth=0.0, vary_air=0.0)) if pasture == "steady" else build(draws()[int(pasture[1:])])
    sq = Square(2500.0, 100.0, seed, supply)
    herd = Herd(sq.land, sq.standing(10), seed, 10, species)
    rng = np.random.default_rng([seed, 42])
    sex = np.array([rng.integers(2) if s is None else s for s, _ in KINDS[kind]])
    age = np.array([a or rng.integers(3, 11) - 0.6 for _, a in KINDS[kind]])
    kg = np.where(sex == 1, np.interp(age, KG[0], KG[2]), np.interp(age, KG[0], KG[1]))
    at = np.full(len(sex), 1250.0)
    herd.add(sex, np.round(age * 365).astype(int), kg, 0.08, at, at)
    grown = (herd.a["sex"] == 0) & (herd.years >= 2)
    herd.a["conceived"][grown] = 285
    for y in range(years):
        births = 0
        for _ in range(12):
            births += herd.step(sq.food(herd.month, herd.standing)).births
            if herd.n == 0:
                return 0.0, y + 1
        if ((herd.a["sex"] == 0) & (herd.years > 1)).sum() >= 3 and births:
            return 1.0, y + 1
    return 0.0, years


def tell():
    for pasture in ("steady", "d6"):
        for kind in KINDS:
            z = [np.load(p)["out"] for p in Path("out/few").glob(f"{pasture}_{kind}_*.npz")]
            if z:
                w, y = np.concatenate(z).T
                p, n = w.mean(), len(w)
                print(f"{pasture:7s}{kind:20s}{n:4d} tries, works {p:.0%} (give or take {1.96 * np.sqrt(max(p * (1 - p), 1 / n) / n):.0%}); years to a group, middle {np.median(y[w == 1]) if w.any() else np.nan:.0f}; to the end if not {np.median(y[w == 0]) if (w == 0).any() else np.nan:.0f}")


if __name__ == "__main__":
    Path("out/few").mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "tell":
        tell()
    else:
        pasture, kind, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        np.savez(f"out/few/{pasture}_{kind}_{a}.npz", out=[live(pasture, kind, s) for s in range(a, b)])
