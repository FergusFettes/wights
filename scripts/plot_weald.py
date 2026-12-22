"""out/weald_spread.png: deer in the same 30 draws on four states of weald's ground."""
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

np.seterr(all="ignore")
get = lambda p: np.concatenate([np.load(f"out/{p}{i}.npz")["long"] for i in (0, 1)])
A, B = get("jweald"), get("jarrive")
rows = [("bracken everywhere", A[:, 0]), ("after 100 years", B[:, 1]), ("after 30 years", B[:, 0]), ("no bracken", A[:, 1])]
BLUE, ORANGE, INK, SOFT, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e4e4e4"
fig, ax = plt.subplots(figsize=(9, 4.6), facecolor="white")
fig.subplots_adjust(left=0.19, right=0.86, top=0.78, bottom=0.14)
for y, (name, x) in enumerate(rows[::-1]):
    n, ok = np.nanmean(x[:, 15:, 0], 1) / 25, np.nanmin(x[:, :, 0], 1) > 0
    v = np.sort(n[ok])
    ax.scatter(v, y + 0.16 * np.resize([0, 1, -1], len(v)), s=64, color=BLUE, alpha=0.75, edgecolor="white", lw=1.2, zorder=3)
    ax.plot([np.median(v)] * 2, [y - 0.34, y + 0.34], color=INK, lw=2, zorder=4)
    ax.text(1.02, y, f"{(~ok).sum()} of {len(ok)}\ndied out", transform=ax.get_yaxis_transform(), va="center", color=INK, fontsize=10)
ax.axvline(24, color=ORANGE, lw=2, zorder=1)
ax.text(25, 3.62, "Rum, about 24", color=INK, fontsize=10, va="center")
ax.set_yticks(range(4), [r[0] for r in rows[::-1]]); ax.set_ylim(-0.5, 3.8); ax.set_xlim(0)
ax.set_xlabel("deer of a year or older per km2, mean of years 15 to 44", color=SOFT)
ax.grid(axis="x", color=GRID); ax.set_axisbelow(True); ax.tick_params(length=0, colors=INK)
for s in ax.spines.values(): s.set_visible(False)
fig.text(0.02, 0.93, "No state of the ground pins the number of deer down", fontsize=14, weight="bold", color=INK)
fig.text(0.02, 0.865, "Each dot is one herd that lasted 45 years; the bar is the middle one. The same 30 draws of all sourced numbers in every row.", fontsize=9.5, color=SOFT)
fig.savefig("out/weald_spread.png", dpi=130)
