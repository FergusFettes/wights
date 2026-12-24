"""The 1 km2 rule of docs/predictions.md 85 fitted to the fine herds of browse_square.py: uv run python scripts/browse_fit.py"""

from itertools import product
from pathlib import Path

import numpy as np

R = np.concatenate([np.load(f)["rows"] for f in sorted(Path("out/square").glob("*.npz"))])
C = {k: R[:, i] for i, k in enumerate(("deer", "mix", "one", "body", "seed", "year", "km2", "offer", "crowns", "grass", "eaten", "stood", "young"))}


_, g = np.unique(np.stack([C[k] for k in ("deer", "mix", "one", "body", "seed", "year")]), axis=1, return_inverse=True)
g = g.ravel()
C["round"] = (np.bincount(g, C["grass"]) / np.bincount(g))[g]  # grass in the 5 km round about


def share(p, deer, offer, crowns, grass, round_):
    q0, k, c, a = p
    return -np.expm1(-q0 * (1 + k * crowns) * deer * (grass + a) / (round_ + a) / (offer + c))


def fit(at):
    """Least squares on kg eaten and on the share together, each over its own spread."""
    d, o, w, e, g, u = (C[k][at] for k in ("deer", "offer", "crowns", "eaten", "grass", "round"))
    ok = o > 0.05
    d, o, w, e, g, u = (v[ok] for v in (d, o, w, e, g, u))
    seen = np.minimum(e / o, 1)

    def off(p):
        s = share(p, d, o, w, g, u)
        return ((s - seen) ** 2).mean() / seen.var() + ((s * o - e) ** 2).mean() / e.var() + 4 * ((s * o).sum() / e.sum() - 1) ** 2

    best = (np.inf, None)
    for t in product(np.geomspace(0.05, 10, 12), (0, 1, 4), np.geomspace(0.5, 50, 8), (0.05, 0.2, 1, 10)):
        v = off(t)
        if v < best[0]:
            best = (v, t)
    v, p = best
    step = 0.2
    while step > 0.005:
        for i in range(4):
            for f in (1 + step, 1 / (1 + step)):
                t = list(p)
                t[i] = t[i] * f if t[i] else step / 4
                if off(t) < v:
                    v, p = off(t), tuple(t)
                    break
            else:
                continue
            break
        else:
            step /= 2
    s = share(p, d, o, w, g, u)
    r2 = 1 - ((s - seen) ** 2).mean() / seen.var()
    by = [f"{(s * o)[d == n].sum() / e[d == n].sum():.2f}" for n in (2, 5, 10)]
    return p, r2, by, (seen - s).std()


if __name__ == "__main__":
    print("share of all browse eaten, by deer held, mix, one_day; bodies apart")
    for n in (2, 5, 10):
        for mix in (0.6, 2.0):
            v = [[C["eaten"][a].sum() / C["offer"][a].sum() for b in (0, 3, 8, 22) for a in [(C["deer"] == n) & (C["mix"] == mix) & (C["one"] == one) & (C["body"] == b)]] for one in (0, 1)]
            stood = [C["stood"][(C["deer"] == n) & (C["mix"] == mix) & (C["one"] == one)].mean() for one in (0, 1)]
            print(f"{n:3d} mix {mix}: two days' biting {np.round(v[0], 2)}, one {np.round(v[1], 2)}, ratio of means {np.mean(v[1]) / np.mean(v[0]):.2f}; deer stood {stood[0]:.1f}, {stood[1]:.1f}")
    print("fits: q0, k, c, a; share of the spread in the share told; kg told over kg eaten at 2, 5, 10; sd left")
    for mix in (0.6, 2.0):
        for one in (0, 1):
            for b in (0, 3, 8, 22, None):
                at = (C["mix"] == mix) & (C["one"] == one) & ((C["body"] == b) if b is not None else True)
                p, r2, by, sd = fit(at)
                print(f"mix {mix} one_day {one} body {b}: {p[0]:.2f}, {p[1]:.2f}, {p[2]:.1f}, {p[3]:.2f}; {r2:.2f}; {by}; {sd:.2f}")
