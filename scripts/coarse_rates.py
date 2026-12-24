"""Yearly rates of the fine model by class, for the 1 km form (docs/coarse-deer.md), from the runs of scripts/spread.py. scripts/coarse_rates.py NAME
Classes by age in November: calf, yearling, two, grown (3 to 8), old. Crowding: deer of all ages per km2 within `reach` cells of the deer's own, at the start of the year."""

import sys
from pathlib import Path

import numpy as np

CLASS = ("calf", "yearling", "two", "grown", "old")
SIDE = 12


def klass(days):
    y = days // 365
    return np.select([y < 1, y < 2, y < 3, y < 9], [0, 1, 2, 3], 4)


def ground(i, seed=0):
    """Share of each ground by km2 on the made-up square of a draw, rows by columns by ground, and its supply's draw."""
    from joint import build, draws

    from wights.standin import Square

    c = Square(1000.0 * SIDE, 100.0, i + seed, build(draws()[i])[1]).cover
    return c.reshape(SIDE, 10, SIDE, 10, -1).mean((1, 3))


def crowd(r, reach, room=None):
    """Crowding round each row's home in its year, edges allowed for: deer per km2, or per TYPICAL deer of room."""
    c = np.zeros((int(r[:, 0].max()) + 1, SIDE, SIDE))
    x, y = (np.clip((r[:, k] // 1000).astype(int), 0, SIDE - 1) for k in (5, 6))
    t = r[:, 0].astype(int)
    np.add.at(c, (t, y, x), 1)
    pad = np.pad(c, ((0, 0), (reach, reach), (reach, reach)))
    one = np.pad(np.ones((SIDE, SIDE)) if room is None else room / 20.0, reach)
    win = lambda a: sum(a[..., i : i + SIDE, j : j + SIDE] for i in range(2 * reach + 1) for j in range(2 * reach + 1))  # noqa: E731
    return (win(pad) / win(one))[t, y, x]


def years(r, reach=1, room=None):
    """One row a deer-year: year, sex, class, crowding, lived, calf alive next November, shift of home x and y."""
    r = r[np.lexsort((r[:, 0], r[:, 1]))]
    d = crowd(r, reach, room)
    nxt = np.append((r[1:, 1] == r[:-1, 1]) & (r[1:, 0] == r[:-1, 0] + 1), False)
    last = r[:, 0].max()
    young = r[r[:, 4] < 365]
    had = set(zip(young[:, 2].astype(int), young[:, 0].astype(int)))
    calf = np.array([(int(i), int(t) + 1) in had for t, i in r[:, :2]])
    dx, dy = (np.append(np.diff(r[:, k]), 0) for k in (5, 6))
    keep = r[:, 0] < last
    return np.column_stack([r[:, 0], r[:, 3], klass(r[:, 4]), d, nxt, calf, np.where(nxt, dx, np.nan), np.where(nxt, dy, np.nan)])[keep]


if __name__ == "__main__":
    cut = (0, 2, 5, 10, 15, 20, 30, 45, 200)
    for f in sorted(Path("out/spread").glob(f"{sys.argv[1]}_*.npz"))[:: int(sys.argv[2]) if len(sys.argv) > 2 else 1]:
        q = years(np.load(f)["rows"])
        print(f.stem)
        for s in (0, 1):
            for k in range(5):
                w = q[(q[:, 1] == s) & (q[:, 2] == k)]
                b = np.digitize(w[:, 3], cut) - 1
                print(f"  {'hind stag'.split()[s]} {CLASS[k]:9s} lives", " ".join(f"{w[b == j, 4].mean():.2f}" if (b == j).sum() > 15 else "  . " for j in range(8)), " calf" if s == 0 else "", " ".join(f"{w[b == j, 5].mean():.2f}" if (b == j).sum() > 15 else "  . " for j in range(8)) if s == 0 else "", " moves on 1 km", f"{np.nanmean(np.hypot(w[:, 6], w[:, 7]) > 1000):.3f}")
        g = q[(q[:, 1] == 0) & (q[:, 2] == 3)]
        by = [g[(g[:, 0] == y), 4].mean() for y in range(20, 60) if (g[:, 0] == y).sum() > 30]
        print("  grown hinds alive by year, 5 50 95 %:", np.percentile(by, [5, 50, 95]).round(2) if by else None)
