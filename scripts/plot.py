"""One picture: the century, and survival and births against Rum's building years. out/century.png"""
import csv

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, INK, SOFT, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({"font.family": "sans-serif", "font.size": 10, "text.color": INK, "axes.edgecolor": GRID, "xtick.color": SOFT, "ytick.color": SOFT, "axes.labelcolor": SOFT})
z = np.load("out/century.npz", allow_pickle=True)
rum = {k: np.array([float(r[k]) for r in csv.DictReader(open("data/rum_rates_building.csv"))]) for k in next(csv.reader(open("data/rum_rates_building.csv")))}
fig = plt.figure(figsize=(11, 8.6), facecolor="white")
gs = fig.add_gridspec(2, 1, height_ratios=[1, 1.25], hspace=0.42, left=0.2, right=0.97, top=0.9, bottom=0.08)
fig.text(0.2, 0.955, "Red deer for 100 years on a made-up 10 km square", fontsize=15, weight="bold")
ax = fig.add_subplot(gs[0])
y = np.arange(len(z["n"]))
for k, c, name in (("f", BLUE, "hinds"), ("m", ORANGE, "stags")):
    ax.plot(y, z[k], color=c, lw=2, solid_capstyle="round", label=name)
ax.set_title("Hinds and stags of a year or older, each 1 June", loc="left", fontsize=11, color=INK)
ax.set_ylim(0); ax.set_xlim(0, len(y) - 1); ax.set_xlabel("year"); ax.legend(frameon=False, loc="upper left", ncols=2)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
bx = fig.add_subplot(gs[1])
rows = [("Hinds of 3 with a calf", "dams3", "birth_age3"), ("Older hinds with a calf", "dams4", "birth_over3"), ("Calves, birth to October", "summer_f", "calf_summer_f"),
        ("Calves, October to May", "winter_f", "calf_winter_f"), ("Yearling females", "yearling_f", "yearling_f"), ("Yearling males", "yearling_m", "yearling_m"),
        ("Hinds 2 to 8", "prime_f", "prime_f"), ("Stags 2 to 8", "prime_m", "prime_m"), ("Older hinds", "old_f", "old_f"), ("Older stags", "old_m", "old_m")]
early, full = slice(3, 10), slice(-40, None)
for i, (name, a, b) in enumerate(rows):
    for dy, c, u, v in ((-0.16, BLUE, np.nanmean(z[a][early]), np.nanmean(z[a][full])), (0.16, ORANGE, rum[b][:3].mean(), rum[b][-6:].mean())):
        bx.plot([u, v], [i + dy] * 2, color=c, lw=2, solid_capstyle="round")
        bx.plot(u, i + dy, "o", ms=8, mfc="white", mec=c, mew=2); bx.plot(v, i + dy, "o", ms=9, mfc=c, mec="white", mew=1.2)
bx.set_yticks(range(len(rows)), [r[0] for r in rows], color=INK); bx.invert_yaxis(); bx.set_xlim(0, 1.02)
bx.set_xlabel("share a year (hollow: few deer; filled: many)")
bx.set_title("Births and survival, few deer to many. Survival was fitted by eye to these Rum years, so this shows fit, not proof", loc="left", fontsize=11, color=INK)
h = [plt.Line2D([], [], color=c, lw=2, marker="o", ms=8, label=t) for c, t in ((BLUE, "model: years 4 to 10, then the last 40"), (ORANGE, "Rum: 1974 to 1976, then 1980 to 1985"))]
bx.legend(handles=h, frameon=False, loc="lower left")
for q in (ax, bx):
    q.grid(axis="y" if q is ax else "x", color=GRID, lw=1); q.set_axisbelow(True); q.tick_params(length=0)
    for s in q.spines.values(): s.set_visible(False)
fig.savefig("out/century.png", dpi=130)
