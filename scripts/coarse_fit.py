"""Rates of the 1 km form from the fine model's runs (docs/coarse-deer.md). scripts/coarse_fit.py NAME[:SEED],NAME[:SEED] DRAW...     data/coarse/<DRAW>.npz"""

import sys
from pathlib import Path

import numpy as np
from coarse_rates import SIDE, ground, years

from wights.coarse import SLOW, Rates, crowding, pulls, save, wear


def odds(d, y, off):
    """Log odds as a line in each column of d, with offsets, by Newton's way and a weak pull to no slope."""
    x = np.column_stack([np.ones(len(d)), d])
    w, weak = np.array([1.0, 0.0, 0.0]), np.array([0.01, 1.0, 1.0])
    for _ in range(25):
        p = 1 / (1 + np.exp(-np.clip(x @ w + off, -20, 20)))
        w = w + np.linalg.solve((x.T * (p * (1 - p))) @ x + np.diag(weak), x.T @ (y - p) - weak * w)
    return w


def place(r):
    """Year and cell of each row, and the deer in every cell each November."""
    t, u, v = r[:, 0].astype(int), *(np.clip((r[:, k] // 1000).astype(int), 0, SIDE - 1) for k in (5, 6))
    heads = np.zeros((t.max() + 1, SIDE, SIDE))
    np.add.at(heads, (t, v, u), 1)
    return t, v, u, heads


def recent(heads):
    """Deer in every cell of late years, as the 1 km form keeps them."""
    past = np.zeros_like(heads)
    for y, h in enumerate(heads):
        past[y] = past[y - 1] + (h - past[y - 1]) / SLOW if y else h / SLOW
    return past


def held(runs):
    """Deer per km2 that each ground came to hold, from the last 15 years, none under 2."""
    n = np.concatenate([place(r)[3][-15:].mean(0).ravel() for r, _ in runs])
    return np.maximum(np.linalg.lstsq(np.concatenate([c.reshape(-1, 4) for _, c in runs]), n, rcond=None)[0], 2.0)


def moves(runs, hold):
    """Yearly shifts of homes in km: what pulls them, and what is left over."""
    x, d, group = [], [], []
    for r, cover in runs:
        r = r[np.lexsort((r[:, 0], r[:, 1]))]
        t, v, u, heads = place(r)
        k = np.flatnonzero((r[1:, 1] == r[:-1, 1]) & (r[1:, 0] == r[:-1, 0] + 1))
        flow = np.stack([pulls(h, cover @ hold, 11) for h in recent(heads)])
        age, sex = r[k, 4] // 365, r[k, 3]
        group.append(np.select([age == 0, sex == 0, age > 1], [0, 1, 2], -1))
        x.append(flow[t[k], v[k], u[k]])
        d.append((r[k + 1, 5:7] - r[k, 5:7]) / 1000)
    x, d, group = (np.concatenate(a) for a in (x, d, group))
    pull, wander = np.zeros((3, 2)), np.zeros((3, 4000, 2))
    for g in range(3):
        X, y = x[group == g], d[group == g]
        A = X.reshape(-1, 2)
        pull[g] = np.linalg.solve(A.T @ A + 0.1 * np.eye(2), A.T @ y.ravel())
        left = y - X @ pull[g]
        wander[g] = left[np.random.default_rng(g).integers(len(left), size=4000)]
    return pull, wander


def pressed(r, room):
    """Crowding and wear at each row of `years`, as logs."""
    r = r[np.lexsort((r[:, 0], r[:, 1]))]
    t, v, u, heads = place(r)
    worn = np.stack([wear(h, room) for h in recent(heads)])
    crowd = np.stack([crowding(h, room) for h in heads])
    return np.log1p(np.column_stack([crowd[t, v, u], worn[t, v, u]]))[t < t.max()]


def fit(runs):
    """runs: rows of deer and cover of the ground, each."""
    hold = held(runs)
    q, d = [], []
    for j, (r, cover) in enumerate(runs):
        q.append(years(r, 1, cover @ hold))
        q[-1][:, 0] += 1000 * j
        d.append(pressed(r, cover @ hold))
    q = np.concatenate(q)
    d = np.concatenate(d)
    ys, at = np.unique(q[:, 0], return_inverse=True)
    parts = [((q[:, 1] == s) & (q[:, 2] == k), 4) for s in (0, 1) for k in range(5)] + [((q[:, 1] == 0) & (q[:, 2] == k), 5) for k in range(5)]
    u = np.zeros((len(ys), 15))
    w = np.zeros((15, 3))
    w[10] = -9, 0, 0
    # Crowding and wear first, then the year's luck from what they leave: fitted together, luck takes up the slow worsening that is wear's.
    for j, (m, col) in enumerate(parts):
        if j == 10:
            continue
        w[j] = odds(d[m], q[m, col], 0.0)
        for _ in range(40):
            p = 1 / (1 + np.exp(-(w[j, 0] + d[m] @ w[j, 1:] + u[at[m], j])))
            g = np.bincount(at[m], q[m, col] - p, len(ys)) - u[:, j] / 0.5
            u[:, j] += np.clip(g / (np.bincount(at[m], p * (1 - p), len(ys)) + 1 / 0.5), -0.5, 0.5)  # small steps: where nearly all live, a full one runs away
    heads = np.bincount(at)
    u = u[(ys % 1000 >= 10) & (heads > 150)]
    pull, wander = moves(runs, hold)
    return Rates(w[:10], w[10:], u, 0.3 * float(u[:, 3].std()), pull, wander, 3.0, 4, hold)


if __name__ == "__main__":
    Path("data/coarse").mkdir(parents=True, exist_ok=True)
    for i in sys.argv[2:]:
        runs = [(name, int(seed or 0)) for name, _, seed in (a.partition(":") for a in sys.argv[1].split(","))]
        r = fit([(np.load(f"out/spread/{name}_{i}.npz")["rows"], ground(int(i), seed)) for name, seed in runs])
        save(f"data/coarse/{i}.npz", r)
        print(f"draw {i}: hinds grown {r.live[3].round(2)}, calving {r.calve[3].round(2)}, {len(r.years)} years, shift of grown hinds {r.years[:, 3].std():.2f}, hinds' homes pulled {r.pull[1].round(3)} km, room {r.room.round()}")
