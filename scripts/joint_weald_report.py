"""What the draws on weald's ground say, on each state of the ground: jweald or jarrive."""
import glob
import sys

import numpy as np

np.seterr(all="ignore")
z = [np.load(f, allow_pickle=True) for f in sorted(glob.glob(f"out/{sys.argv[1]}?.npz"))]
D, L = (np.concatenate([q[k] for q in z]) for k in ("draws", "long"))
names = list(z[0]["names"])
q = lambda x, p=(5, 25, 50, 75, 95): np.round(np.nanpercentile(x, p), 1)
rank = lambda x: np.argsort(np.argsort(x)).astype(float)
for b, name in enumerate(dict(jweald=("bracken everywhere", "no bracken"), jarrive=("ground of 30 years", "ground of 100 years"))[sys.argv[1]]):
    late = L[:, b, 15:, 0]
    n, out = np.nanmean(late, 1) / 25, np.nanmin(L[:, b, :, 0], 1) == 0
    ok = ~out
    spans = np.array([[x[i : i + 11].max() / x[i : i + 11].min() for i in range(20)] for x in late[ok]])
    print(f"{name}: {len(D)} draws, {out.sum()} died out | deer per km2 5 25 50 75 95%, all {q(n)}, living {q(n[ok])} | living within 17 to 28: {((n > 17) & (n < 28))[ok].mean():.2f}, below 24: {(n < 24)[ok].mean():.2f}")
    print(f"  swing over 30 years {q(np.nanmax(late, 1)[ok] / np.nanmin(late, 1)[ok])}, over any 11 {np.median(spans):.1f}")
    for what, col in (("heather in winter diet", 4), ("calves' winter", 2), ("prime hinds", 3), ("prime stags", 8), ("older hinds with calf", 5), ("hind kg in October", 7)):
        print(f"  {what:23s} 5 50 95% {np.round(np.nanpercentile(np.nanmean(L[ok, b, 15:, col], 1), (5, 50, 95)), 2)}")
    c = np.array([np.corrcoef(rank(D[:, i]), rank(n))[0, 1] for i in range(len(names))])
    print("  rank correlation with deer:", ", ".join(f"{names[i]} {c[i]:+.2f}" for i in np.argsort(-abs(c))[:6]))
