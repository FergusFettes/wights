"""Rules as they were before they were made faster, kept to check the new ones against."""

import heapq

import numpy as np
from numba import njit


@njit
def old_over(wet, ny, nx, size, c0, c, detour):
    """Width, m, of the widest water on the straight way between two dry cells, 0 if there is none or if a way round on land is no longer than
    `detour`. `wet` is the shortest way across the water at each cell, m, 0 where dry. Of the longest stretch of water met, the middle counts."""
    r0, q0, r1, q1 = c0 // nx, c0 % nx, c // nx, c % nx
    n = 4 * max(abs(r1 - r0), abs(q1 - q0))
    if n == 0:
        return 0.0
    most, run, best, end, pr, pq = 0.0, 0, 0, 0, r0, q0
    for k in range(1, n + 1):
        r, q = int(np.floor(r0 + 0.5 + (r1 - r0) * k / n)), int(np.floor(q0 + 0.5 + (q1 - q0) * k / n))
        if r != pr and q != pq:  # through a corner: a slanting river is not slipped by
            most = max(most, min(wet[pr * nx + q], wet[r * nx + pq]))
        run = run + 1 if wet[r * nx + q] > 0 else 0
        if run > best:
            best, end = run, k
        pr, pq = r, q
    if best > 0:
        k = end - (best - 1) // 2
        most = wet[int(np.floor(r0 + 0.5 + (r1 - r0) * k / n)) * nx + int(np.floor(q0 + 0.5 + (q1 - q0) * k / n))]
    if most == 0:
        return 0.0
    # Is there a way round? It would stay within half of `detour` of the middle.
    half = int(detour / 2 / size) + 1
    top, left, m = (r0 + r1) // 2 - half, (q0 + q1) // 2 - half, 2 * half + 1
    if not (0 <= r0 - top < m and 0 <= q0 - left < m and 0 <= r1 - top < m and 0 <= q1 - left < m):
        return most
    far = np.full((m, m), np.inf)
    far[r0 - top, q0 - left] = 0.0
    heap = [(0.0, r0 - top, q0 - left)]
    while heap:
        d, i, j = heapq.heappop(heap)
        if d > detour:
            return most
        if i == r1 - top and j == q1 - left:
            return 0.0
        if d > far[i, j]:
            continue
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                r, q = top + i + a, left + j + b
                if not (0 <= i + a < m and 0 <= j + b < m and 0 <= r < ny and 0 <= q < nx) or wet[r * nx + q] > 0:
                    continue
                if a and b and wet[(r - a) * nx + q] > 0 and wet[r * nx + q - b] > 0:
                    continue
                e = d + size * np.hypot(a, b)
                if e < far[i + a, j + b]:
                    far[i + a, j + b] = e
                    heapq.heappush(heap, (e, i + a, j + b))
    return most


@njit
def old_sward(c, K, stock, share, worth, order, per_gut, digest, part, into, h, twig, s, ha, w, over):
    """Grass and the litter it dies into eaten as one food, live and dead in every mouthful: how fast by all that stands, live picked w times as readily as its weight. It takes the place of its first kind, whose number is returned; part is each kind's share of the gut it fills."""
    stand, picked, first = 0.0, 0.0, -1
    for k in range(K):
        part[c, k] = 0.0
        if k != h and k != twig and (into[k] >= 0 or (into == k).any()):
            first = k if first < 0 else first
            x = stock[c, k] * 1e-6 / (ha * over[c, k])
            stand += x
            part[c, k] = x * (w if into[k] >= 0 else 1.0)
            picked += part[c, k]
            share[c, k] = worth[c, k] = 0.0
    if picked <= 0:
        order[c] = np.argsort(-worth[c])  # grass is worth nothing here, so it goes behind the rest
        return first
    gut = 0.0
    for k in range(K):
        part[c, k] /= picked * per_gut[c, k]
        gut += part[c, k]
    for k in range(K):
        part[c, k] /= gut
        worth[c, first] += part[c, k] * per_gut[c, k] * digest[c, k] * s.me * 1e-3
    share[c, first] = s.bite * gut * max(0.0, min(1.0, (stand - s.leave) / (s.full - s.leave)))
    order[c] = np.argsort(-worth[c])
    return first


def old_split(eaten, on_offer, choice, xp=np):
    """Share bitten of what each tree offers, (..., tree), when `eaten` in all was taken: 1 - exp(-choice x), x such that it adds up. Told for trees that offer nothing too: what one would lose if it stood there."""
    on_offer, choice = 1.0 * xp.asarray(on_offer), 1.0 * xp.asarray(choice)
    want = 1.0 * xp.asarray(eaten)[..., None]
    lo, hi = xp.zeros(want.shape), xp.full(want.shape, 60.0) / choice.min()
    for _ in range(60):
        x = 0.5 * (lo + hi)
        short = (on_offer * -xp.expm1(-choice * x)).sum(-1, keepdims=True) < want
        lo, hi = xp.where(short, x, lo), xp.where(short, hi, x)
    return -xp.expm1(-choice * hi) * (want > 0)
