"""Rates of the 1 km form from the fine model's runs (docs/coarse-deer.md). scripts/coarse_fit.py NAME DRAW...     data/coarse/<DRAW>.npz"""

import sys
from pathlib import Path

import numpy as np
from coarse_rates import SIDE, ground, years

from wights.coarse import Rates, pulls, save


def odds(d, y, off):
    """Log odds as a line in d, with offsets, by Newton's way and a weak pull to no slope."""
    w = np.array([1.0, 0.0])
    x = np.column_stack([np.ones(len(d)), d])
    for _ in range(25):
        p = 1 / (1 + np.exp(-np.clip(x @ w + off, -20, 20)))
        w = w + np.linalg.solve((x.T * (p * (1 - p))) @ x + np.diag([0.01, 1.0]), x.T @ (y - p) - np.array([0.01, 1.0]) * w)
    return w


def held(r, cover):
    """Deer per km2 that each ground came to hold, from the last 15 years, none under 2."""
    r = r[r[:, 0] > r[:, 0].max() - 15]
    n = np.zeros((SIDE, SIDE))
    np.add.at(n, tuple(np.clip((r[:, k] // 1000).astype(int), 0, SIDE - 1) for k in (6, 5)), 1 / 15)
    return np.maximum(np.linalg.lstsq(cover.reshape(-1, 4), n.ravel(), rcond=None)[0], 2.0)


def moves(r, room):
    """Yearly shifts of homes in km: what pulls them, and what is left over."""
    r = r[np.lexsort((r[:, 0], r[:, 1]))]
    c = np.clip((r[:, 5:7] // 1000).astype(int), 0, SIDE - 1)
    t = r[:, 0].astype(int)
    heads = np.zeros((t.max() + 1, SIDE, SIDE))
    np.add.at(heads, (t, c[:, 1], c[:, 0]), 1)
    pull, wander = np.zeros((3, 2)), np.zeros((3, 4000, 2))
    k = np.flatnonzero((r[1:, 1] == r[:-1, 1]) & (r[1:, 0] == r[:-1, 0] + 1))
    age, sex = r[k, 4] // 365, r[k, 3]
    flow = np.stack([pulls(h, room, 11) for h in heads])
    for g, m in enumerate((age == 0, (age > 0) & (sex == 0), (age > 1) & (sex == 1))):
        q = k[m]
        x = np.moveaxis(flow[t[q], c[q, 1], c[q, 0]], 1, 0)
        d = (r[q + 1, 5:7] - r[q, 5:7]).T / 1000
        X, y = x.reshape(-1, 2), d.reshape(-1)
        pull[g] = np.linalg.solve(X.T @ X + 0.1 * np.eye(2), X.T @ y)
        left = (d - x @ pull[g]).T
        wander[g] = left[np.random.default_rng(g).integers(len(left), size=4000)]
    return pull, wander


def fit(r, cover):
    runs, q = [r], []
    hold = held(r, cover)
    room = cover @ hold
    for j, r in enumerate(runs):
        w = years(r, 1, room)
        w[:, 0] += 1000 * j
        q.append(w)
    q = np.concatenate(q)
    d = np.log1p(q[:, 3])
    ys, at = np.unique(q[:, 0], return_inverse=True)
    parts = [((q[:, 1] == s) & (q[:, 2] == k), 4) for s in (0, 1) for k in range(5)] + [((q[:, 1] == 0) & (q[:, 2] == k), 5) for k in range(5)]
    u = np.zeros((len(ys), 15))
    w = np.zeros((15, 2))
    w[10] = -9, 0
    for _ in range(6):
        for j, (m, col) in enumerate(parts):
            if j == 10:
                continue
            w[j] = odds(d[m], q[m, col], u[at[m], j])
            for _ in range(3):
                p = 1 / (1 + np.exp(-(w[j, 0] + w[j, 1] * d[m] + u[at[m], j])))
                g = np.bincount(at[m], q[m, col] - p, len(ys)) - u[:, j] / 0.5
                u[:, j] += g / (np.bincount(at[m], p * (1 - p), len(ys)) + 1 / 0.5)
    heads = np.bincount(at)
    u = u[(ys % 1000 >= 10) & (heads > 150)]
    pull, wander = moves(r, room)
    return Rates(w[:10], w[10:], u, 0.3 * float(u[:, 3].std()), pull, wander, 3.0, 4, hold)


if __name__ == "__main__":
    Path("data/coarse").mkdir(parents=True, exist_ok=True)
    for i in sys.argv[2:]:
        r = fit(np.load(f"out/spread/{sys.argv[1]}_{i}.npz")["rows"], ground(int(i)))
        save(f"data/coarse/{i}.npz", r)
        print(f"draw {i}: hinds grown {r.live[3].round(2)}, calving {r.calve[3].round(2)}, {len(r.years)} years, shift of grown hinds {r.years[:, 3].std():.2f}, hinds' homes pulled {r.pull[1].round(3)} km, room {r.room.round()}")
