"""Crossings used against crossings available, Norwegian red deer, build animals only (docs/predictions.md 27).

uv run --with numba python scripts/norway_crossings.py     needs norway_water.py and norway_roads.py"""

import heapq

import numba as nb
import numpy as np
from norway_gaps import PART, build
from scipy.spatial import cKDTree

RES, WEST, NORTH = 25, 270_000, 7_115_000
ROUND, HOURS, TURNS, FAST = 3000.0, 2.05, 5, 10_000.0  # m round on land; h between fixes; random directions a step; m/h no deer keeps up
CLASSES = np.array([0, 50, 200, 1000, np.inf])


@nb.njit(cache=True)
def meets(grid, x0, y0, x1, y1):
    """Highest code met on the straight line, and the longest run of codes above 0: its middle and length, m."""
    d = np.hypot(x1 - x0, y1 - y0)
    n = int(d / (RES / 2)) + 1
    top, run, best, end = 0, 0, 0, 0
    for i in range(n + 1):
        f = i / n
        v = grid[int((NORTH - (y0 + f * (y1 - y0))) // RES), int((x0 + f * (x1 - x0) - WEST) // RES)]
        top = max(top, v)
        run = run + 1 if v > 0 else 0
        if run > best:
            best, end = run, i
    f = (end - (best - 1) / 2) / n
    return top, x0 + f * (x1 - x0), y0 + f * (y1 - y0), best * d / n


@nb.njit(cache=True)
def width(grid, x, y):
    """Shortest way across the water at a point, of 12 directions, m. The grid's water is about a pixel too wide, so one is taken off."""
    least = np.inf
    for k in range(12):
        a, total = np.pi * k / 12, 0.0
        for s in (-1, 1):
            r = 0.0
            while r < 5000 and grid[int((NORTH - (y + s * r * np.sin(a))) // RES), int((x + s * r * np.cos(a) - WEST) // RES)] > 0:
                r += RES / 2
            total += r
        least = min(least, total)
    return max(least - RES, 0.0)


@nb.njit(cache=True)
def parted(grid, x0, y0, x1, y1):
    """True if no way on land from one end to the other is as short as ROUND. Such a way would stay within ROUND / 2 of the middle."""
    half = int(ROUND / 2 / RES) + 1
    r, c = int((NORTH - (y0 + y1) / 2) // RES) - half, int(((x0 + x1) / 2 - WEST) // RES) - half
    m = 2 * half + 1
    a, b = (int((NORTH - y0) // RES) - r, int((x0 - WEST) // RES) - c), (int((NORTH - y1) // RES) - r, int((x1 - WEST) // RES) - c)
    if min(a + b) < 0 or max(a + b) >= m:
        return True
    dist = np.full((m, m), np.inf)
    dist[a] = 0.0
    q = [(0.0, a[0], a[1])]
    while q:
        d, i, j = heapq.heappop(q)
        if d > dist[i, j]:
            continue
        if d > ROUND:
            return True
        if (i, j) == b:
            return False
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                p, s = i + di, j + dj
                if 0 <= p < m and 0 <= s < m and grid[r + p, c + s] == 0:
                    e = d + RES * np.hypot(di, dj)
                    if e < dist[p, s]:
                        dist[p, s] = e
                        heapq.heappush(q, (e, p, s))
    return True


@nb.njit(cache=True, parallel=True)
def judge(water, lines, s):
    """For each step (x0, y0, x1, y1): is it between two places on land; does it cross to a parted side, and how wide, where; class of narrow river met."""
    n = len(s)
    land, wide, at, brook = np.zeros(n, np.bool_), np.full(n, np.nan), np.zeros((n, 2)), np.zeros(n, np.uint8)
    for k in nb.prange(n):
        x0, y0, x1, y1 = s[k]
        i, j = int((NORTH - y1) // RES), int((x1 - WEST) // RES)
        if not (200 <= i < water.shape[0] - 200 and 200 <= j < water.shape[1] - 200) or water[i, j]:
            continue
        land[k] = True
        top, x, y, _ = meets(water, x0, y0, x1, y1)
        brook[k] = meets(lines, x0, y0, x1, y1)[0]
        if top and parted(water, x0, y0, x1, y1):
            wide[k], at[k] = width(water, x, y), (x, y)
    return land, wide, at, brook


def clean(t, e, n, water):
    """Without fixes in water, or thrown far out and straight back."""
    i, j = ((NORTH - n) // RES).astype(int), ((e - WEST) // RES).astype(int)
    on = (i >= 0) & (j >= 0) & (i < water.shape[0]) & (j < water.shape[1])
    ok = on & (water[i.clip(0, water.shape[0] - 1), j.clip(0, water.shape[1] - 1)] == 0)
    dx, dy = np.diff(e), np.diff(n)
    d = np.hypot(dx, dy)
    back = (d[:-1] > 500) & (d[1:] > 500) & (dx[:-1] * dx[1:] + dy[:-1] * dy[1:] < -0.97 * d[:-1] * d[1:])
    ok[1:-1] &= ~back
    return t[ok], e[ok], n[ok], int((~ok).sum())


def on_map(deer, water):
    """Without animals that have no fix on the water map."""
    return {i: v for i, v in deer.items() if len(clean(*v[:3], water)[0]) > 1}


def main():
    nb.set_num_threads(2)
    g = np.load("out/norway/water.npz")
    water, lines, bridges = g["water"], g["lines"], cKDTree(np.r_[g["bridges"], np.load("out/norway/road_crossings.npy")])
    rng = np.random.default_rng(0)
    deer = on_map(build()[0], water)
    steps, who, hours, month, later, dropped = [], [], [], [], [], 0
    for k, (t, e, n, *_) in enumerate(deer.values()):
        t, e, n, d = clean(t, e, n, water)
        dropped += d
        gap, far = np.diff(t) / 3600, np.hypot(np.diff(e), np.diff(n))
        ok = (gap > 0) & (gap <= HOURS) & (far > 0) & (far < FAST * gap)
        steps.append(np.c_[e[:-1], n[:-1], e[1:], n[1:]][ok])
        z = np.minimum(np.arange(1, len(t)) + 2, len(t) - 1)  # two fixes further on, to see if it stayed across
        later.append(np.c_[e[z], n[z]][ok])
        who.append(np.full(ok.sum(), k))
        hours.append(gap[ok])
        month.append((t[:-1][ok] / 86400 / 30.4375 % 12).astype(int))
    s, who, hours, month, later = (np.concatenate(v) for v in (steps, who, hours, month, later))
    print(f"{len(s)} steps, {len(deer)} animals, {hours.sum() / 8766:.0f} deer-years; {dropped} fixes dropped, in water or thrown")
    land, wide, at, brook = judge(water, lines, s)
    got = np.flatnonzero(np.isfinite(wide))
    stayed = np.array([parted(water, *s[i, :2], *later[i]) for i in got])
    d = np.hypot(s[:, 2] - s[:, 0], s[:, 3] - s[:, 1])
    can = []  # the same, with each step turned at random
    for _ in range(TURNS):
        a = rng.random(len(s)) * 2 * np.pi
        can.append(judge(water, lines, np.c_[s[:, :2], s[:, 0] + d * np.cos(a), s[:, 1] + d * np.sin(a)]))
    n_used, n_can = land.sum(), sum(c[0].sum() for c in can)
    cw, cwho, cat, cm = np.concatenate([c[1] for c in can]), np.tile(who, TURNS), np.concatenate([c[2] for c in can]), np.tile(month, TURNS)
    near = np.zeros(len(s), bool)
    near[got] = bridges.query(at[got])[0] <= 300
    cnear = np.zeros(len(cw), bool)
    q = np.flatnonzero(np.isfinite(cw))
    cnear[q] = bridges.query(cat[q])[0] <= 300
    ids = np.unique(who)

    def ratio(u, c):
        """Used over available, and its middle 90 % when whole animals are drawn again."""
        a, b = np.bincount(who[u], minlength=len(deer))[ids], np.bincount(cwho[c], minlength=len(deer))[ids]
        f = n_can / n_used
        pick = rng.integers(0, len(ids), (2000, len(ids)))
        r = f * a[pick].sum(1) / np.maximum(b[pick].sum(1), 1)
        return f * a.sum() / max(b.sum(), 1), np.percentile(r, (5, 95)), a, b

    for name, un, cn in (("away from roads over water", ~near, ~cnear), ("within 300 m of a road over water", near, cnear)):
        print(name)
        for lo, hi in zip(CLASSES[:-1], CLASSES[1:], strict=True):
            u, c = un & (wide >= lo) & (wide < hi), cn & (cw >= lo) & (cw < hi)
            r, (p5, p95), a, b = ratio(u, c)
            years = hours[np.isin(who, ids[b > 0])].sum() / 8766
            keep = stayed[u[got]].mean() if u.any() else np.nan
            print(f"  {lo:5.0f} to {hi:5.0f} m: used {a.sum()} by {(a > 0).sum()} animals (most by one {a.max()}), available {b.sum() / TURNS:.0f} to {(b > 0).sum()} animals over {years:.0f} deer-years; "
                  + (f"used/available {r:.2f} ({p5:.2f} to {p95:.2f})" if a.sum() >= 30 and (a > 0).sum() >= 10 else "too few for a ratio") + f"; still across two fixes on {keep:.0%}")
    for name, m in (("May to October", np.isin(month, range(4, 10))), ("November to April", ~np.isin(month, range(4, 10)))):
        r, (p5, p95), a, _ = ratio(~near & np.isfinite(wide) & m, ~cnear & np.isfinite(cw) & np.tile(m, TURNS))
        print(f"{name}: used {a.sum()}, used/available {r:.2f} ({p5:.2f} to {p95:.2f})")
    # The rare ones: how often, and by how many animals, for every deer-year watched.
    for lo in (200, 500, 1000, 2000):
        u = ~near & (wide >= lo)
        print(f"swims of {lo} m or more, no road near: {u.sum()} by {len(np.unique(who[u]))} of {len(ids)} animals, {1000 * u.sum() / (hours.sum() / 8766):.0f} in 1,000 deer-years")
    far = np.flatnonzero(~near & (wide >= 500))
    print("swims of 500 m or more: width m, m from fix to fix, hours, least speed over the water m/s, month")
    for i in far[np.argsort(-wide[far])] if PART == "build" else ():
        print(f"  {wide[i]:.0f} {d[i]:.0f} {hours[i]:.1f} {wide[i] / hours[i] / 3600:.2f} {month[i] + 1}")
    cb = np.concatenate([c[3] for c in can])
    for k in (3, 4):
        r, (p5, p95), a, _ = ratio(land & (brook == k), cb == k)
        print(f"rivers drawn as lines, width class {k}: met {a.sum()}, used/available {r:.2f} ({p5:.2f} to {p95:.2f})")
    np.savez_compressed(f"out/norway/crossings_{PART}.npz", animal=who[got], width=wide[got], at=at[got], bridge=near[got], month=month[got], stayed=stayed, sex=np.array([v[4] for v in deer.values()]),
                        years=np.bincount(who, hours, len(deer)) / 8766, scale=n_used / n_can, can_animal=cwho[q], can_width=cw[q], can_bridge=cnear[q], can_month=cm[q])


if __name__ == "__main__":
    main()
