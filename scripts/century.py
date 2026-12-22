"""A herd for many years on a made-up square. Writes out/<name>.npz: one row a deer year (June to May), and monthly pictures."""
import argparse
import os
import time

import warnings

import numpy as np

from wights import RED_DEER, Herd
from wights.standin import Square, Supply
from wights.start import founders

warnings.simplefilter("ignore")
p = argparse.ArgumentParser()
p.add_argument("name"); p.add_argument("--years", type=int, default=100); p.add_argument("--start", type=int, default=300)
p.add_argument("--seed", type=int, default=0); p.add_argument("--size", type=float, default=100); p.add_argument("--set", nargs="*", default=[])
p.add_argument("--supply", nargs="*", default=[]); p.add_argument("--side", type=float, default=10000); p.add_argument("--film", action="store_true")
a = p.parse_args()
num = lambda q: {k: eval(v) for k, v in (x.split("=") for x in q)}  # noqa: E731, S307
sq = Square(side=a.side, size=a.size, seed=a.seed, supply=Supply(**num(a.supply)))
h = Herd(sq.land, sq.standing(5), a.seed, 5, RED_DEER._replace(**num(a.set)))
founders(h, a.start, a.seed)
CLASS = ("yearling", "prime", "old")
rows, film, use = [], [], np.zeros(sq.land.shape)
t0 = time.time()
for y in range(a.years):
    if h.n == 0:
        break
    who = {k: h.a[k].copy() for k in ("ident", "sex", "dam")}
    age = np.round((h.a["born"] * -1.0 + 365 * (h.month // 12) + 151) / 365).astype(int)  # whole years on 1 June
    row, gone, kinds = {}, [], 0
    for m in range(12):
        o = h.step(sq.food(h.month, h.standing))
        gone.append(o.deaths); kinds = kinds + o.eaten.sum((0, 1)); use += o.presence
        if a.film and y >= a.years - 3 or a.film and y < 40 and m % 12 in (0, 6):
            film.append((o.month, h.a["hx"].copy(), h.a["hy"].copy(), h.a["cell"].copy(), h.a["sex"].copy(), h.years.copy(), h.fat_share.copy()))
        if m in (4, 10):  # diet and weight of autumn and late winter
            tag = "autumn" if m == 4 else "april"
            s, yr, k = h.a["sex"], h.years, h.kg
            for name, q in (("calf", yr < 1), ("yrl", (yr >= 1) & (yr < 2) & (s == 0)), ("hind", (yr > 4) & (s == 0)), ("stag", (yr > 5) & (s == 1))):
                row[f"{name}_{tag}"] = k[q].mean() if q.any() else np.nan
        if m in (7, 8, 9):
            winter = o.eaten.sum((0, 1)) + (winter if m > 7 else 0)
        if m in (0, 1, 2):
            summer = o.eaten.sum((0, 1)) + (summer if m > 0 else 0)
        if m == 4:
            s, yr, k = h.a["sex"], h.years, h.kg
            row["hind_kg"] = k[(s == 0) & (yr > 4)].mean(); row["stag_kg"] = k[(s == 1) & (yr > 5)].mean()
            row["hind_fat"] = h.fat_share[(s == 0) & (yr > 4)].mean(); row["calf_kg"] = k[yr < 1].mean()
    d = np.concatenate(gone)
    dead = set(d[:, 1])
    alive = np.array([i not in dead for i in who["ident"]])
    row["n"] = len(age); row["f"] = (who["sex"] == 0).sum(); row["m"] = (who["sex"] == 1).sum()
    # calves born this deer year, from those alive now and those dead
    cid = np.concatenate([h.a["ident"], d[:, 1]]); csex = np.concatenate([h.a["sex"], d[:, 5]])
    newborn = ~np.isin(cid, who["ident"])
    lost = {i: g for i, g in zip(d[:, 1], d[:, 0] - (h.month // 12 - 1) * 365)}
    for x, tag in ((0, "f"), (1, "m")):
        c = cid[newborn & (csex == x)]
        summer = np.array([lost.get(i, 9999) >= 273 for i in c]) if len(c) else np.zeros(0, bool)
        winter = np.array([i not in lost for i in c]) if len(c) else np.zeros(0, bool)
        row[f"born_{tag}"] = len(c); row[f"summer_{tag}"] = summer.mean() if len(c) else np.nan
        row[f"winter_{tag}"] = winter.sum() / max(summer.sum(), 1)
        for name, lo, hi in (("yearling", 1, 2), ("prime", 2, 9), ("old", 9, 99)):
            q = (who["sex"] == x) & (age >= lo) & (age < hi)
            row[f"{name}_{tag}"] = alive[q].mean() if q.any() else np.nan
    dams = np.concatenate([h.a["dam"][~np.isin(h.a["ident"], who["ident"])], d[~np.isin(d[:, 1], who["ident"]), 7]])
    row["dams3"] = np.isin(who["ident"][(who["sex"] == 0) & (age == 3)], dams).mean()
    row["dams4"] = np.isin(who["ident"][(who["sex"] == 0) & (age > 3)], dams).mean()
    row["births"] = newborn.sum()
    row["per_hind"] = newborn.sum() / max(((who["sex"] == 0) & (age >= 3)).sum(), 1)
    row["heather_winter"], row["heather_summer"] = winter[2] / winter.sum(), summer[2] / summer.sum()
    row["dead_winter"] = winter[1] / winter.sum()
    row["eaten"] = kinds.sum()
    for i, k in enumerate(("green", "dead_grass", "heather", "browse")):
        row["ate_" + k] = kinds[i]
    row["air"] = np.mean([sq.air(12 * y + m) for m in (11, 12, 13, 14)]); row["growth"] = sq.much(y)
    rows.append(row)
out = {k: np.array([r.get(k, np.nan) for r in rows], float) for k in rows[0]}
sec = time.time() - t0
extra = {"cover": sq.cover, "use": use, "size": a.size}
if film:
    extra["film"] = np.array(film, dtype=object)
os.makedirs("out", exist_ok=True); np.savez_compressed(f"out/{a.name}.npz", **out, **extra)
L = slice(-min(40, len(rows)), None); E = slice(3, 10)
print(f"== {a.name}: {len(rows)} years in {sec:.0f} s, last {h.n}; mean of last 40 {out['n'][L].mean():.0f} (sd {out['n'][L].std():.0f}), f:m {out['f'][L].mean() / max(out['m'][L].mean(), 1):.2f}")
print("n", out["n"][::5].astype(int).tolist())
for k in ("dams4", "dams3", "summer_f", "summer_m", "winter_f", "winter_m", "yearling_f", "yearling_m", "prime_f", "prime_m", "old_f", "old_m", "calf_autumn", "calf_april", "yrl_autumn", "yrl_april", "hind_autumn", "hind_april", "stag_autumn", "stag_april", "hind_fat", "heather_winter", "heather_summer", "dead_winter"):
    print(f"  {k:11s} years 4-10 {np.nanmean(out[k][E]):6.2f}   last 40 {np.nanmean(out[k][L]):6.2f}  worst {np.nanmin(out[k][L]):6.2f}")
print("  food share green dead heather browse", np.round([out["ate_" + k][L].sum() / out["eaten"][L].sum() for k in ("green", "dead_grass", "heather", "browse")], 2))
