"""Scores docs/predictions.md 47: the 17 draws, weald's heather as it is and as measured."""

import numpy as np

GOOD = (0, 3, 5, 6, 8, 11, 12, 13, 18, 20, 22, 23, 27, 31, 32, 35, 39)
q = lambda v: np.round(np.nanquantile(v, (0.1, 0.5, 0.9)), 2)  # noqa: E731
long = {"plain": np.array([np.load(f"out/rum_weald/{i}.npz")["long"] for i in GOOD])}
for arm in ("plain", "measured"):
    z = [np.load(f"out/heather/{arm}_{i}.npz") for i in GOOD]
    r = np.array([k["rum"] for k in z])
    if arm == "measured":
        long[arm] = np.array([k["long"] for k in z])
    h = r[:, :, 1]
    print(f"{arm}: hinds 1985 over 1974 {q(h[:, -1] / h[:, 0])}, seen 2.22; worst year {q((h[:, 1:] / h[:, :-1]).min(1))}, seen 0.94; most hinds per km2 {q(h.max(1) / 25)}, seen 16.5; heather in the Rum winters {q(np.nanmean(r[:, :11, 4], 1))}")
    v = long[arm]
    s = [np.median([x[i : i + 12].max() / max(x[i : i + 12].min(), 1) for i in range(20, 89)]) for x in v[:, :, 0]]
    print(f"   100 years: died out {(v[:, -1, 0] == 0).sum()}; deer per km2 {q(np.median(v[:, 20:, 0], 1) / 25)}; heather in winter {q(np.nanmean(v[:, 20:, 4], 1))}; swing {q(s)}; worst year's fall after 20 years {q((v[:, 21:, 0] / np.maximum(v[:, 20:-1, 0], 1)).min(1))}")
