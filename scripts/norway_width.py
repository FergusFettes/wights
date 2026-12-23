"""How willing Norwegian red deer are to cross, by width, sex and season, from what norway_crossings.py kept (docs/predictions.md 28). Build animals only.

uv run --with scipy python scripts/norway_width.py     writes data/norway/willing.csv: 1,000 draws of a and b"""

import numpy as np
from norway_gaps import PART
from scipy.optimize import minimize

z = np.load(f"out/norway/crossings_{PART}.npz")
sex, years, scale = z["sex"], z["years"], float(z["scale"])
A = len(sex)
rng = np.random.default_rng(0)
u = ~z["bridge"]
c = ~z["can_bridge"]


def table(mu, mc):
    return np.bincount(z["animal"][u & mu], minlength=A), np.bincount(z["can_animal"][c & mc], minlength=A)


def tell(name, mu, mc, who):
    a, b = (v[who] for v in table(mu, mc))
    pick = rng.integers(0, len(a), (2000, len(a)))
    r = a[pick].sum(1) / np.maximum(b[pick].sum(1), 1) / scale
    print(f"{name:42s} used {a.sum():5d} by {(a > 0).sum():3d} of {len(a)}, used/available {a.sum() / max(b.sum(), 1) / scale:.2f} ({np.percentile(r, 5):.2f} to {np.percentile(r, 95):.2f}), {1000 * a.sum() / years[who].sum():.0f} in 1,000 deer-years")


print("animals", dict(zip(*np.unique(sex, return_counts=True), strict=True)), "deer-years", {k: years[sex == k].sum().round(1) for k in np.unique(sex)})
rut, cw, uw = (8, 9), z["can_width"], z["width"]
for k in np.unique(sex):
    who = np.flatnonzero(sex == k)
    for name, lo in (("50 m or more", 50), ("200 m or more", 200), ("500 m or more", 500), ("1 km or more", 1000)):
        tell(f"{k} {name}", uw >= lo, cw >= lo, who)
    for name, months in (("Dec to Mar", (11, 0, 1, 2)), ("Apr to Aug", (3, 4, 5, 6, 7)), ("Sep and Oct", rut), ("Nov", (10,))):
        tell(f"{k} 50 m or more, {name}", (uw >= 50) & np.isin(z["month"], months), (cw >= 50) & np.isin(z["can_month"], months), who)

# used against available as a choice: log odds = log(scale a) - b log(w / 200)
x = np.r_[np.log(np.minimum(uw, 9999)[u & (uw >= 50)] / 200), np.log(np.minimum(cw, 9999)[c & (cw >= 50)] / 200)]
y = np.r_[np.ones((u & (uw >= 50)).sum()), np.zeros((c & (cw >= 50)).sum())]
who = np.r_[z["animal"][u & (uw >= 50)], z["can_animal"][c & (cw >= 50)]]


def fit(w):
    f = lambda p: np.sum(w * (np.logaddexp(0, p[0] - p[1] * x) - y * (p[0] - p[1] * x)))  # noqa: E731
    p = minimize(f, (np.log(0.45 * scale), 0.2), method="BFGS").x
    return np.exp(p[0]) / scale, p[1]


a, b = fit(np.ones(len(x)))
draws = np.array([fit(np.bincount(rng.integers(0, A, A), minlength=A)[who].astype(float)) for _ in range(1000)])
print(f"willingness at 200 m: {a:.2f} ({np.percentile(draws[:, 0], 5):.2f} to {np.percentile(draws[:, 0], 95):.2f}); falls as width^-{b:.2f} ({np.percentile(draws[:, 1], 5):.2f} to {np.percentile(draws[:, 1], 95):.2f})")
for w in (50, 200, 1000, 3000, 10_000):
    v = draws[:, 0] * (w / 200) ** -draws[:, 1]
    print(f"  {w} m: {a * (w / 200) ** -b:.2f} ({np.percentile(v, 5):.2f} to {np.percentile(v, 95):.2f})")
if PART == "build":
    np.savetxt("data/norway/willing.csv", draws, "%.4f", ",", header="a,b", comments="")
