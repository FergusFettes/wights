"""Swing of the living draws against growth between years, and Rum's own spread."""
import glob
import numpy as np
z = [np.load(f, allow_pickle=True) for f in sorted(glob.glob("out/joint?.npz"))]
D, L = (np.concatenate([q[k] for q in z]) for k in ("draws", "long"))
names = list(z[0]["names"]); g = D[:, names.index("vary_growth")]
out = np.nanmin(L[:, :, 0], 1) == 0; n = L[:, 15:, 0]
s = np.nanmax(n, 1) / np.maximum(np.nanmin(n, 1), 1)
for lo, hi in ((0.13, 0.187), (0.187, 0.243), (0.243, 0.30)):
    q = (g >= lo) & (g <= hi)
    print(f"growth spread {lo:.2f} to {hi:.2f}: {q.sum()} draws, died out {out[q].mean():.2f}, middle swing of the living {np.median(s[q & ~out]):.1f}")
w = np.array([[r[i:i+11].max() / max(r[i:i+11].min(), 1) for i in range(15, 35)] for r in L[~out][:, :, 0]])
print("swing within any 11 years, as long as Rum's record: middle", np.median(w).round(1), "| share of windows at or under Rum's 1.7:", (w <= 1.7).mean().round(2))
