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
