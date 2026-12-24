"""Forms of the 1 km2 browsing rule, each fitted to two grounds and tried on the third; the mean of 18 bodies, mix 0.6 (docs/predictions.md 86): uv run --with scipy python scripts/floor_forms.py"""

import numpy as np
from floor_fit import load
from scipy.optimize import minimize


def mean_body(pattern):
    """One row to a km2 and arm, the 18 bodies' mean."""
    z = load(pattern)
    at = (z["mix"] == 0.6) & (z["seed"] != 2) & (z["seed"] != 8)
    z = {k: v[at] for k, v in z.items()}
    arm = np.lexsort((z["level"], z["deer"], z["body"]))
    z = {k: v[arm] for k, v in z.items()}
    n = len(np.unique(z["body"]))
    return {k: v.reshape(n, -1).mean(0) for k, v in z.items()}


def form(name, p, z):
    q, a, c, m, *more = np.exp(p)
    F, g, r, rf = z["floor"] * z["crowns"] / 1000, z["grass"], z["round"], z["round_floor"] / 1000
    draw, dull = (g + a) / (r + a), 1.0
    if "pull" in name:
        draw = (g + more[0] * F + a) / (r + more[0] * rf + a)
    if "power" in name:
        draw = draw ** more[0]
    if "fed" in name:
        dull = 1 / (1 + more[0] * r)
    if "here" in name:
        dull = 1 / (1 + more[0] * g)
    if "crowded" in name:
        F = F ** more[0]
    return z["offer"] * -np.expm1(-q * (1 + m * F) * z["deer"] * draw * dull / (z["offer"] + c))


def fit(name, zs, extra):
    def off(p):
        v = 0
        for z in zs:
            for n in (2, 5, 10):
                at = (z["deer"] == n) & (z["offer"] > 0.05)
                e, s = z["eaten"][at], form(name, p, z)[at]
                v += ((s - e) ** 2 * z["land"][at]).mean() / (e**2).mean() + (((s - e) / z["offer"][at]) ** 2).mean() / ((e / z["offer"][at]) ** 2).mean() + 2 * np.log(s.sum() / e.sum()) ** 2
        return v / 3 / len(zs)

    start = np.log([0.6, 0.15, 10.0, 3.0] + [0.5] * extra)
    r = min((minimize(off, start + d, method="Nelder-Mead", options=dict(maxiter=1500, maxfev=1500, xatol=1e-3, fatol=1e-6)) for d in (0, 0.5)), key=lambda r: r.fun)
    return r.x, r.fun, off


if __name__ == "__main__":
    G = {"made up": mean_body("fit_*_1.npz"), "Humber": mean_body("humber_*.npz"), "Lakes": mean_body("lakes_*.npz")}

    def ratio(name, p, z):
        arms = sorted(set(zip(z["deer"], z["level"])))
        s = form(name, p, z)
        return [round(float((s * z["land"])[a].sum() / (z["eaten"] * z["land"])[a].sum()), 2) for d, v in arms for a in [(z["deer"] == d) & (z["level"] == v)]]

    for k, z in G.items():
        print(k, "arms, deer and floor:", sorted({(int(d), int(v)) for d, v in zip(z["deer"], z["level"])}))
    for name, extra in (("as frozen", 0), ("pull", 1), ("power", 1), ("fed", 1), ("here", 1), ("crowded", 1)):
        left = [(out, ratio(name, fit(name, [z for k, z in G.items() if k != out], extra)[0], G[out])) for out in G]
        p, v, _ = fit(name, list(G.values()), extra)
        print(f"{name}: all three {v:.3f}, numbers {np.round(np.exp(p), 3)}; " + "; ".join(f"{o} left out, told over fine {r}" for o, r in left))
        if name == "as frozen":
            base = p
    logs = []
    for box in ("humber", "lakes"):
        z = load(f"{box}_*.npz")
        for b in np.unique(z["body"]):
            for m in (0.6, 2.0):
                at = (z["body"] == b) & (z["mix"] == m) & (z["deer"] == 5) & (z["seed"] == 7)
                y = {k: v[at] for k, v in z.items()}
                q = np.linspace(-6, 3, 400)
                got = [(form("", np.r_[x, base[1:]], y) * y["land"]).sum() for x in q]
                logs.append((b, m, np.interp((y["eaten"] * y["land"]).sum(), got, q)))
    logs = np.array(logs)
    each = np.array([[logs[(logs[:, 0] == b) & (logs[:, 1] == m), 2].mean() for b in np.unique(logs[:, 0])] for m in (0.6, 2.0)])
    print("q by place, 36 of body and mix: tenth, middle, nine tenths", np.round(np.exp(np.quantile(each, [0.1, 0.5, 0.9])), 3), "; mix 0.6 alone", np.round(np.exp(np.quantile(each[0], [0.1, 0.5, 0.9])), 3))
