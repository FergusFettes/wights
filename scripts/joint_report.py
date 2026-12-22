"""What the 200 draws say. Prints a table and draws out/spread.png."""
import csv
import glob

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

warn = np.seterr(all="ignore")
z = [np.load(f, allow_pickle=True) for f in sorted(glob.glob("out/joint?.npz"))]
D, L, R = (np.concatenate([q[k] for q in z]) for k in ("draws", "long", "rum"))
names = list(z[0]["names"])
late = L[:, 15:, 0]
n = np.nanmean(late, 1) / 25
out = np.nanmin(L[:, :, 0], 1) == 0
q = lambda x, p=(5, 25, 50, 75, 95): np.round(np.nanpercentile(x, p), 1)
print("draws", len(D), "died out", out.sum(), "| all: 5 25 50 75 95%", q(n), "| living", q(n[~out]))
print("swing (highest over lowest, years 15 to 44), living:", q(np.nanmax(late, 1)[~out] / np.nanmin(late, 1)[~out]))
rum = {k: np.array([float(r[k]) for r in csv.DictReader(open("data/rum_counts_building.csv"))]) for k in ("all", "female")}
rate = {k: np.array([float(r[k]) for r in csv.DictReader(open("data/rum_rates_building.csv"))]) for k in ("birth_age3", "birth_over3", "calf_winter_f", "calf_winter_m", "prime_f", "prime_m")}
print("share of living draws within Rum's 17 to 28:", ((n > 17) & (n < 28))[~out].mean().round(2), " Rum mean", (rum["all"].mean() / 12).round(1), "at percentile", (n < rum["all"].mean() / 12).mean().round(2))
for name, col, seen in (("calves' winter", 2, np.r_[rate["calf_winter_f"], rate["calf_winter_m"]]), ("prime hinds", 3, rate["prime_f"]), ("prime stags", 8, rate["prime_m"]), ("older hinds with calf", 5, rate["birth_over3"]), ("hinds of 3 with calf", 6, rate["birth_age3"]), ("heather, winter diet", 4, None), ("hind kg in October", 7, None)):
    v = np.nanmean(L[~out][:, 15:, col], 1)
    print(f"{name:24s} model 5 50 95%: {np.round(np.nanpercentile(v, (5, 50, 95)), 2)}", "" if seen is None else f"  Rum mean {seen.mean():.2f}, at percentile {(v < seen.mean()).mean():.2f}")
rank = lambda x: np.argsort(np.argsort(x)).astype(float)
c = np.array([np.corrcoef(rank(D[:, i]), rank(n))[0, 1] for i in range(len(names))])
for i in np.argsort(-abs(c))[:10]:
    print(f"  {names[i]:12s} rank correlation with deer {c[i]:+.2f}")
g = R[:, :, 0] / R[:, :1, 0] * rum["all"][0]  # as if from Rum's 206
r = rum["all"][:11]
band = np.nanpercentile(g, (10, 25, 50, 75, 90), 0)
print("Rum years 1974 to 1984, 10 50 90%:\n", np.round(band[[0, 2, 4]]).astype(int), "\n seen", r.astype(int), "\n years inside middle 80%:", ((r >= band[0]) & (r <= band[4])).sum(), "of", len(r))
BLUE, ORANGE, INK, SOFT, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({"font.size": 10, "text.color": INK, "xtick.color": SOFT, "ytick.color": SOFT, "axes.labelcolor": SOFT})
fig, (a, b) = plt.subplots(2, 1, figsize=(9, 8), facecolor="white", gridspec_kw={"hspace": 0.42, "left": 0.09, "right": 0.96, "top": 0.9, "bottom": 0.08})
fig.text(0.09, 0.955, "How many deer do the measured numbers allow?", fontsize=15, weight="bold")
top = 5 * np.ceil(np.nanmax(n) / 5)
a.hist(n, bins=np.arange(0, top + 2.5, 2.5), color=BLUE, rwidth=0.92)
a.axvspan(rum["all"].min() / 12, rum["all"].max() / 12, color=ORANGE, alpha=0.18, lw=0)
a.text(rum["all"].max() / 12 + 0.6, a.get_ylim()[1] * 0.92, "Rum, 1974 to 1985", color=INK, va="top")
a.set_title("200 draws of all sourced numbers together, each on a made-up 5 km square", loc="left", fontsize=11)
a.set_xlabel("deer of a year or older per km2, mean of years 15 to 44"); a.set_ylabel("draws")
y = np.arange(1974, 1985)
b.fill_between(y, band[0], band[4], color=BLUE, alpha=0.12, lw=0, label="model, middle 80%"); b.fill_between(y, band[1], band[3], color=BLUE, alpha=0.2, lw=0, label="model, middle half")
b.plot(y, band[2], color=BLUE, lw=2, label="model, middle"); b.plot(np.arange(1974, 1986), rum["all"], color=ORANGE, lw=2, marker="o", ms=6, mec="white", label="counted on Rum")
b.set_ylim(0); b.set_title("From Rum's 206 deer, with Tiree's weather. Made-up ground, nobody leaves", loc="left", fontsize=11); b.legend(frameon=False, loc="upper left", ncols=2)
for ax in (a, b):
    ax.grid(axis="y", color=GRID, lw=1); ax.set_axisbelow(True); ax.tick_params(length=0)
    for s in ax.spines.values(): s.set_visible(False)
fig.savefig("out/spread.png", dpi=130)
