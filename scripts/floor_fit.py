"""The shape of docs/predictions.md 86 fitted to out/floor/fit_*.npz, one q to each body and mix: uv run --with scipy python scripts/floor_fit.py"""

from pathlib import Path

import numpy as np
from scipy.optimize import minimize

COLS = ("body", "mix", "deer", "level", "seed", "land", "offer", "crowns", "grass", "floor", "round", "round_floor", "eaten")


def load(pattern):
    R = np.concatenate([np.load(f)["rows"] for f in sorted(Path("out/floor").glob(pattern))])
    return {k: R[:, i] for i, k in enumerate(COLS)}


def push(z, k, m, f, a, c):
    """Biting before q."""
    F = z["floor"] * z["crowns"] / 1000
    return (1 + k * z["crowns"] + m * F) * z["deer"] * (z["grass"] + f * F + a) / (z["round"] + f * z["round_floor"] / 1000 + a) / (z["offer"] + c)


def member(z):
    return np.unique(np.stack([z["body"], z["mix"]]), axis=1, return_inverse=True)


def solve(x, z, i, n):
    """q of each member, so that its kg eaten in all come out right; bisection in the log."""
    lo, hi = np.full(n, -9.0), np.full(n, 6.0)
    want = np.bincount(i, z["eaten"] * z["land"], n)
    for _ in range(40):
        q = (lo + hi) / 2
        got = np.bincount(i, z["land"] * z["offer"] * -np.expm1(-np.exp(q)[i] * x), n)
        lo, hi = np.where(got < want, q, lo), np.where(got < want, hi, q)
    return q


def fit(z, free=(1, 1, 1, 1, 1), at=(1.0, 1.0, 0.5, 0.2, 6.0)):
    z = {k: v[z["offer"] > 0.05] for k, v in z.items()}
    u, i = member(z)
    i, n = i.ravel(), u.shape[1]
    seen = np.minimum(z["eaten"] / z["offer"], 1)
    on = [j for j in range(5) if free[j]]

    def full(v):
        p = [0.0] * 5
        for j, x in zip(on, v):
            p[j] = np.exp(np.clip(x, -9, 6))
        return p

    def off(v):
        x = push(z, *full(v))
        s = -np.expm1(-np.exp(solve(x, z, i, n))[i] * x)
        return ((s - seen) ** 2).mean() / seen.var() + (((s - seen) * z["offer"]) ** 2).mean() / z["eaten"].var()

    r = min((minimize(off, np.log([at[j] for j in on]) + d, method="Nelder-Mead", options=dict(maxiter=900, xatol=1e-3, fatol=1e-6)) for d in (0, 0.7)), key=lambda r: r.fun)
    p = full(r.x)
    x = push(z, *p)
    q = solve(x, z, i, n)
    s = -np.expm1(-np.exp(q)[i] * x)
    r2 = 1 - ((s - seen) ** 2).mean() / seen.var()
    by = {(d, v): round(float((s * z["offer"])[(z["deer"] == d) & (z["level"] == v)].sum() / z["eaten"][(z["deer"] == d) & (z["level"] == v)].sum()), 2) for d in (2, 5, 10) for v in (250, 800)}
    return p, u, q, r2, by


if __name__ == "__main__":
    z = load("fit_*.npz")
    for name, free in (("all five", (1, 1, 1, 1, 1)), ("no m", (1, 0, 1, 1, 1)), ("no f", (1, 1, 0, 1, 1)), ("blind to the floor", (1, 0, 0, 1, 1)), ("no k", (0, 1, 1, 1, 1))):
        p, u, q, r2, by = fit(z, free)
        print(f"{name}: k {p[0]:.2f}, m {p[1]:.2f}, f {p[2]:.2f}, a {p[3]:.3f}, c {p[4]:.1f}; tells {r2:.3f}; told over eaten {by}; q middle {np.exp(q.mean()):.3f}, sd log {q.std(ddof=1):.2f}")
        if name == "all five":
            print("   q:", ", ".join(f"{int(b)}/{m} {np.exp(v):.2f}" for (b, m), v in zip(u.T, q)))
