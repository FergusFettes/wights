"""What the runs of scripts/river.py show: deer-days and food on each bank, crossings by month, and where deer cross."""

import numpy as np

CASES = ["open_spey_high", "wall_spey_high", "river_spey_high", "river_spey_low", "river_middle_low", "fords_spey_high", "fords_middle_low"]
N, COL = 50, 25


def crossed_at(a, b, trips, fords):
    """Row where each trip crosses: on the straight line, or the ford nearest to it in cost if only the north half is shallow."""
    ra, ca, rb, cb = a // N, a % N, b // N, b % N
    rows = np.arange(N)
    gap = lambda r1, c1, r2, c2: np.maximum(abs(r1 - r2), abs(c1 - c2)) + 0.41421 * np.minimum(abs(r1 - r2), abs(c1 - c2))  # noqa: E731
    d = gap(ra[:, None], ca[:, None], rows, COL) + gap(rb[:, None], cb[:, None], rows, COL)
    if fords:
        d[:, N // 2:] = np.inf
    straight = ra + (rb - ra) * (COL - ca) / (cb - ca)
    pick = (d + 1e-4 * abs(rows - straight[:, None])).argmin(1)  # among equals, the one nearest the straight line
    return np.bincount(pick, trips, N)


print(f"{'case':18s} east bank, share of deer-days in years 1 3 5 10 | east food over west, last 3 y | deer at end | crossings a deer a year | in Dec to Mar")
for c in CASES:
    v = [np.load(f"out/river/{c}_{s}.npz") for s in range(3)]
    days = np.mean([x["days"].reshape(10, 12, 2).sum(1) for x in v], 0)
    east = days[:, 1] / days.sum(1)
    stock = np.array([x["stock"][-36:].mean(0) for x in v])
    alive = [int(x["alive"][-1]) for x in v]
    cr = np.array([x["crossings"].reshape(10, 12)[-5:].mean(0) for x in v])
    head = np.array([x["alive"].reshape(10, 12)[-5:].mean() for x in v])
    month = (int(v[0]["start"]) + np.arange(12)) % 12
    winter = np.isin(month, (11, 0, 1, 2))
    print(f"{c:18s} " + " ".join(f"{east[y]:.2f}" for y in (0, 2, 4, 9)) + f" | {np.mean(stock[:, 1] / stock[:, 0]):.2f} | {alive} | {np.mean(cr.sum(1) / head):.0f} | {cr[:, winter].sum() / max(cr.sum(), 1):.2f}")
    if cr.sum():
        where = sum(crossed_at(x["a"], x["b"], x["trips"], c.startswith("fords")) for x in v)
        print(" " * 19 + "crossings by km from the north, %:", (where.reshape(5, 10).sum(1) / where.sum() * 100).round().astype(int), " last 200 m of the fords:", f"{where[23:25].sum() / where.sum():.0%}")
