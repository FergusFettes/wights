"""Growth of hinds when few on weald's plants, by draw, against who died out (docs/predictions.md 46)."""

import numpy as np
from joint import NAMES, draws

D = draws()[:40]
F = np.array([np.load(f"out/few_weald/{i}.npy") for i in range(40)])
L = np.array([np.load(f"out/rum_weald/{i}.npz")["long"] for i in range(40)])
R = np.array([np.load(f"out/rum_weald/{i}.npz")["rum"] for i in range(40)])
gone = L[:, -1, 0] == 0
h = np.maximum(F[:, :, 1], 0.5)
r = np.array([np.polyfit(np.arange(8), np.log(v[2:10]), 1)[0] for v in h])
q = lambda v: np.round(np.nanquantile(v, (0.1, 0.5, 0.9)), 2)  # noqa: E731
print("hinds a year when few, log rate, 10 50 90 %:", q(r), "; best", r.max().round(2))
print(f"shrink when few: {(r[gone] < 0).sum()} of {gone.sum()} that died out, {(r[~gone] < 0).sum()} of {(~gone).sum()} that lived; at 0.16 or more: {(r >= 0.16).sum()}, draws {np.flatnonzero(r >= 0.16)}")
for name, k in (("hinds calving over 3", 5), ("calving at 3", 6), ("calves through winter", 2), ("prime hinds a year", 3), ("October hind kg", 7), ("heather in winter", 4)):
    print(f"   {name}: all {q(np.nanmean(F[:, 2:, k], 1))}; best ten {np.nanmean(F[np.argsort(-r)[:10], 2:, k]).round(2)}")
rank = lambda v: np.argsort(np.argsort(v)).astype(float)  # noqa: E731
c = [np.corrcoef(rank(D[:, k]), rank(r))[0, 1] for k in range(len(NAMES))]
print("goes with growth when few:", ", ".join(f"{NAMES[k]} {c[k]:+.2f}" for k in np.argsort(-np.abs(c))[:8]))
rise = R[:, -1, 1] / np.maximum(R[:, 0, 1], 1)
top = np.argsort(-r)[:10]
print("the ten that grow best: Rum hinds 1985 over 1974", np.sort(rise[top]).round(2), "deer per km2 at 100 years", np.sort(np.median(L[top, 20:, 0], 1) / 25).round(0), "heather in winter", np.nanmean(L[top, 20:, 4]).round(2))
ok = r >= 0.16
print(f"\nthe {ok.sum()} that pass the mark: died out {gone[ok].sum()} (of the others {gone[~ok].sum()} of {(~ok).sum()}); Rum hinds 1985 over 1974 {q(rise[ok])}, others {q(rise[~ok])}")
grass = D[:, NAMES.index("grass_cover")]
land = np.arange(40) % 5
for i in np.flatnonzero(ok)[np.argsort(rise[ok])]:
    print(f"   {i:2d} map {land[i]} grass {grass[i]:.2f} pick {D[i, NAMES.index('pick')]:+.3f} grows {r[i]:.2f} rise {rise[i]:.2f} died {gone[i]} Rum hinds", R[i, :, 1].astype(int).tolist())
c = [np.corrcoef(rank(D[ok, k]), rank(rise[ok]))[0, 1] for k in range(len(NAMES))]
print("among them, goes with Rum's rise:", ", ".join(f"{NAMES[k]} {c[k]:+.2f}" for k in np.argsort(-np.abs(c))[:7]))
