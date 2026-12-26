"""One month of days for all animals. Everything is decided on the state at the start of a step, and drawn from a
hash of seed, animal and day, so storage order cannot matter. Food is int64 mg, energy int64 J."""

import heapq

import numpy as np
from numba import njit

ACCIDENT, NEWBORN, HUNGER, LEFT, DROWNED = 0, 1, 2, 3, 4
TRIP_MAX = 15  # days
CAUSES = ("accident", "newborn", "hunger", "left", "drowned")
# energy book, J
EATEN, KEEP, COLD, WALK, WOMB_HEAT, MILK_HEAT, LAID_HEAT, DEAD = range(8)
BOOK = ("eaten", "keep", "cold", "walk", "womb_heat", "milk_heat", "laid_heat", "dead")
WEIGHED, OFF_MAP, NOT_WALKABLE, NO_WAY, REFUSED, BOUND, SAME = range(7)  # diary.WHY
STAYED, TOPPED, HEATHER, TRIP, FOLLOWED = range(5)  # diary.SECOND


@njit(cache=True, inline="always")
def _mix(x):
    x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return x ^ (x >> np.uint64(31))


@njit(cache=True, inline="always")
def draw(seed, who, day, k):
    """Uniform in (0, 1) for one use k of one animal on one day."""
    x = _mix(np.uint64(seed) + np.uint64(0x9E3779B97F4A7C15) * np.uint64(who + 1))
    x = _mix(x + np.uint64(0xD1B54A32D192ED03) * np.uint64(day * 64 + k + 1))
    return ((x >> np.uint64(11)) + 0.5) * (1.0 / 9007199254740992.0)


@njit(cache=True, inline="always")
def _pair(u, v):
    r = np.sqrt(-2.0 * np.log(u))
    return r * np.cos(2 * np.pi * v), r * np.sin(2 * np.pi * v)


@njit(cache=True)
def over(wet, ny, nx, size, c0, c, detour, bank):
    """Width, m, of the widest water on the straight way between two dry cells, 0 if there is none or if a way round on land is no longer than
    `detour`. `wet` is the shortest way across the water at each cell, m, 0 where dry. Of the longest stretch of water met, the middle counts. `bank` as banks() has it: no way round leads from one piece of ground to another."""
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
    if bank[c0] >= 0 and bank[c] >= 0 and bank[c0] != bank[c]:
        return most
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


@njit(cache=True)
def nearest(wet, ny, nx):
    """Cells to the nearest water, the larger of rows and columns, so no straight way shorter than this meets any."""
    d = np.where(wet > 0, 0, ny + nx).reshape(ny, nx)
    for turn in (1, -1):
        for i in range(ny):
            for j in range(nx):
                y, x = (i, j) if turn > 0 else (ny - 1 - i, nx - 1 - j)
                for r, q in ((y - turn, x - 1), (y - turn, x), (y - turn, x + 1), (y, x - turn)):
                    if 0 <= r < ny and 0 <= q < nx:
                        d[y, x] = min(d[y, x], d[r, q] + 1)
    return d.ravel()


@njit(cache=True, inline="always")
def width(seen, wet, ny, nx, size, c0, c, detour):
    """over(), but at once where no water is near enough to matter, and looked up if asked before. Each cell's answers lie together, 16 by 16 cells round it."""
    near, pairs, wide, bank = seen
    r, q = c // nx, c % nx
    if max(abs(r - c0 // nx), abs(q - c0 % nx)) < near[c0]:
        return 0.0
    pair = c0 * ny * nx + c
    k = (c0 * 256 + (r & 15) * 16 + (q & 15)) & (len(pairs) - 1)
    if pairs[k] != pair:
        pairs[k], wide[k] = pair, over(wet, ny, nx, size, c0, c, detour, bank)
    return wide[k]


@njit(cache=True)
def _trip(s, seed, who, sex, day, x, y, land, wet, swim, seen):
    """The cell a deer is away at today on a trip from its home at x, y, or -1. Water is judged from the cell it is in, `now`. All is drawn from the day it set out, so nothing need be kept."""
    ny, nx, size, walkable, now = land
    rate = (s.trips_m if sex == 1 else s.trips_f) / 365.0
    for back in range(TRIP_MAX):
        out = day - back
        if draw(seed + 104729, who, out, 0) >= rate or draw(seed + 104729, who, out, 1) >= (1 - 1 / s.trip_days) ** back:
            continue
        r, turn = min(s.trip_m * draw(seed + 104729, who, out, 2) ** (-1.0 / s.trip_fall), s.trip_most), 2 * np.pi * draw(seed + 104729, who, out, 3)
        jx, jy = int(np.floor((x + r * np.cos(turn)) / size)), int(np.floor((y + r * np.sin(turn)) / size))
        if jx < 0 or jy < 0 or jx >= nx or jy >= ny or not walkable[jy * nx + jx]:
            continue
        c = jy * nx + jx
        if wet.size > 0:
            wide = width(seen, wet, ny, nx, size, now, c, swim[5])
            if wide > 0 and draw(seed + 104729, who, out, 4) > _willing(wide, swim, sex):
                continue
        return c
    return -1


@njit(cache=True, inline="always")
def _willing(w, swim, sex):
    """Chance that a deer takes up a place it thought of across water `w` m wide. Never 0."""
    return min(1.0, swim[0] * (w / 200.0) ** -swim[1] * (swim[2] if sex == 1 else 1.0) * swim[3])


@njit(cache=True, inline="always")
def _milk(age, s):
    if age >= s.milk_days:
        return 0.0
    return 0.6 + 0.4 * age / 25 if age < 25 else np.exp(-(age - 25) / s.milk_fall)


@njit(cache=True, inline="always")
def _feed(a, b, K, order, share, worth, fill, able):
    """Fill the gut from cells a and b (the same cell counts once), best food first. share is the part of a
    gut that can be bitten in a day by a deer whose gut is as big as its bite; able is bite over gut. Returns MJ at gut 1."""
    fill[:] = 0.0
    left, v, p, q = 1.0, 0.0, 0, 0 if a != b else K
    while left > 0 and (p < K or q < K):
        if q >= K or (p < K and worth[a, order[a, p]] >= worth[b, order[b, q]]):
            k, c, z = order[a, p], a, 0
            p += 1
        else:
            k, c, z = order[b, q], b, 1
            q += 1
        part = min(left, share[c, k] * able)
        fill[z, k] = part
        left -= part
        v += part * worth[c, k]
    return v


@njit(cache=True, inline="always")
def _bitten(s, stand, half):
    """Share of a full day's biting that `stand` kg per ha of grass gives."""
    if s.thin == 1:
        return stand / (stand + half)
    if s.thin == 2:  # GrazFeed's relative eating rate times relative grazing time, sheep
        return min(1.0, (1 - np.exp(-0.00151 * stand)) * (1 + 0.6 * np.exp(-1.35 * (0.00112 * stand) ** 2)))
    if s.thin == 3:
        return min(1.0, stand / 1577.0)
    return max(0.0, min(1.0, (stand - s.leave) / (s.full - s.leave)))


@njit(cache=True)
def _thin(c, K, stock, share, per_gut, into, h, twig, s, ha, over):
    """Grass bitten by Species.thin: each kind as it stands alone, but all of it together no more than so much grass gives in a day."""
    stand, green, each = 0.0, 0.0, 0.0
    for k in range(K):
        grass = into[k] >= 0
        for j in range(K):
            grass |= into[j] == k
        if grass and k != h and k != twig:
            x = stock[c, k] * 1e-6 / (ha * over[c, k])
            f = _bitten(s, x, s.half_live if into[k] >= 0 else s.half_dead)
            stand, green, each = stand + x, green + (x if into[k] >= 0 else 0.0), each + f
            share[c, k] = s.bite / per_gut[c, k] * f
    if each <= 0:
        return
    all_ = _bitten(s, stand, (green * s.half_live + (stand - green) * s.half_dead) / stand)
    if all_ < each:
        for k in range(K):
            grass = into[k] >= 0
            for j in range(K):
                grass |= into[j] == k
            if grass and k != h and k != twig:
                share[c, k] *= all_ / each


@njit(cache=True, inline="always")
def _ranked(order, worth, c, K):
    """The foods of cell c by worth, best first, equals as they are numbered; np.argsort(-worth[c]) without a new array."""
    for k in range(K):
        j = k
        while j > 0 and worth[c, order[c, j - 1]] < worth[c, k]:
            order[c, j] = order[c, j - 1]
            j -= 1
        order[c, j] = k


@njit(cache=True)
def _sward(c, K, stock, share, worth, order, per_gut, digest, part, into, h, twig, s, ha, w, over):
    """Grass and the litter it dies into eaten as one food, live and dead in every mouthful: how fast by all that stands, live picked w times as readily as its weight. It takes the place of its first kind, whose number is returned; part is each kind's share of the gut it fills."""
    stand, picked, first = 0.0, 0.0, -1
    for k in range(K):
        part[c, k] = 0.0
        grass = into[k] >= 0
        for j in range(K):
            grass |= into[j] == k
        if grass and k != h and k != twig:
            first = k if first < 0 else first
            x = stock[c, k] * 1e-6 / (ha * over[c, k])
            stand += x
            part[c, k] = x * (w if into[k] >= 0 else 1.0)
            picked += part[c, k]
            share[c, k] = worth[c, k] = 0.0
    if picked <= 0:
        _ranked(order, worth, c, K)  # grass is worth nothing here, so it goes behind the rest
        return first
    gut = 0.0
    for k in range(K):
        part[c, k] /= picked * per_gut[c, k]
        gut += part[c, k]
    for k in range(K):
        part[c, k] /= gut
        worth[c, first] += part[c, k] * per_gut[c, k] * digest[c, k] * s.me * 1e-3
    share[c, first] = s.bite * gut * max(0.0, min(1.0, (stand - s.leave) / (s.full - s.leave)))
    _ranked(order, worth, c, K)
    return first


@njit(cache=True)
def under_snow(s, deep, tall):
    """How fast a deer feeds on a plant `tall` cm high under `deep` cm of snow, against bare ground: what stands out is free, the rest is pawed for, slower with each cm and hardly at all past snow_dig."""
    if deep <= 0:
        return 1.0
    pawed = 1 / (1 + s.snow_slow * deep) / (1 + np.exp((deep - s.snow_dig) / s.snow_soft))
    out = max(0.0, 1 - deep / tall) if tall > 0 else 0.0
    return out + (1 - out) * pawed


@njit(cache=True)
def _heath(a, b, share, worth, fill, able, g, h):
    """A day on heath: grass g and heather h, each from the better of the two places, by what a gut of it is worth and how much of a gut can be bitten."""
    y, z = 0 if share[a, g] >= share[b, g] else 1, 0 if share[a, h] >= share[b, h] else 1
    at, on = (a, b)[y], (a, b)[z]
    grass, heather = min(1.0, share[at, g] * able), min(1.0, share[on, h] * able)
    if grass * heather <= 0:
        return
    v = heather * worth[on, h]
    x = min(heather, max(1 - grass, v / (v + grass * worth[at, g])))
    fill[:] = 0.0
    fill[z, h], fill[y, g] = x, min(grass, 1 - x)


@njit(cache=True, inline="always")
def _cold(s, i, a, b, air, chill, W, base, shelter):
    """MJ a day that cold costs animal i between cells a and b."""
    if air.size == 1:
        return chill[i] * (1 - 0.5 * (shelter[a] + shelter[b]))
    out = 0.0
    for c in (a, b):
        t = s.warm - air[c]
        out += 0.5 * W[i] ** 0.75 * max(0.0, s.heat * t * W[i] ** -0.25 - max(base[i], s.heat * t * s.hardy**-0.25)) * (1 - shelter[c])
    return out


@njit(cache=True)
def _early(a, b, K, order, share, per_gut, fill, able, grass, h):
    """Give kind h at least the share of the diet that sheep gave heather with this much herbage standing on the pasture, green and dead (kg/ha)."""
    x = max(share[a, h], share[b, h] if a != b else 0.0) * able
    total = fill.sum()
    if x <= 0 or total <= 0:
        return
    want = np.interp(grass, np.array([250.0, 500, 800, 1000]), np.array([0.60, 0.30, 0.10, 0.04]))
    z = 0 if share[a, h] >= (share[b, h] if a != b else 0.0) else 1
    best = a if z == 0 else b
    part = want / per_gut[best, h]
    part = min(x, total * part / (part + (1 - want) / per_gut[best, order[best, 0]]))
    had = fill[0, h] + fill[1, h]
    if part <= had:
        return
    for q in range(2):
        for k in range(K):
            fill[q, k] = 0.0 if k == h else fill[q, k] * (total - part) / (total - had)
    fill[z, h] = part


@njit(cache=True)
def _browse(a, b, K, share, worth, fill, able, mix, t):
    """Give kind t, food on shrubs and trees, at least its part of a mixed diet: mix x ease against what else is eaten, each by its worth beside browse. share of t is its ease x bite over gut."""
    z = 0 if share[a, t] >= (share[b, t] if a != b else 0.0) else 1
    best = a if z == 0 else b
    most = min(1.0, share[best, t] * able)
    if most <= 0:
        return
    had, rest, g = fill[0, t] + fill[1, t], 0.0, 0.0
    for q in range(2):
        for k in range(K):
            if k != t:
                rest += fill[q, k]
                g += fill[q, k] * worth[a if q == 0 else b, k] / worth[best, t]
    part = min(most, mix * most / (mix * most + g))
    if part <= had:
        return
    left = min(1.0, (1 - part) / rest) if rest > 0 else 0.0
    for q in range(2):
        for k in range(K):
            fill[q, k] = 0.0 if k == t else fill[q, k] * left
    fill[z, t] = part


@njit(cache=True)
def built(s, seed, who):
    """How large this animal grows, against the mean of its sex: one draw for life."""
    return np.exp(s.build * _pair(draw(seed, who, 0, 60), draw(seed, who, 0, 61))[1]) if s.build > 0 else 1.0


@njit(cache=True)
def _lay(s, i, net, sex, lean, fat, frame, fs, years, sun, book, big):
    """Put the day's energy into the body or take what is missing out of it."""
    if net >= 0:
        kg = lean[i] / (s.lean_j * 1e6)
        top, grown = (s.adult_lean_m, s.grown_m) if sex[i] == 1 else (s.adult_lean_f, s.grown_f)
        top *= big
        if lean[i] < frame[i]:
            part, gain = s.refill, s.refill_day * frame[i] / (s.lean_j * 1e6)
        else:
            swing = s.lean_swing * min(1.0, years)
            part = s.lean_first * min(1.0, max(0.0, (grown - years) / (grown - 0.7))) ** s.lean_taper * (1 - swing + swing * sun)
            part *= 1 - min(1.0, years) * (1 - min(1.0, fs / s.fat_first))
            gain = s.grow * (s.grow_m if sex[i] == 1 else 1.0) * max(0.0, top - kg) * (0.65 + 0.35 * sun)
        kept = np.int64(min(net * part * s.lean_eff, gain * s.lean_j * 1e6))
        rest = max(0, net - np.int64(kept / s.lean_eff))
        fatter = np.int64(rest * s.fat_eff)
        lean[i] += kept
        fat[i] += fatter
        frame[i] = max(frame[i], lean[i])
        book[LAID_HEAT] += net - kept - fatter
    else:
        need = np.int64(-net * s.body_worth)
        book[KEEP] -= -net - need
        muscle = np.int64(need * np.exp(-fs / s.burn))
        grease = need - muscle
        if grease > fat[i]:
            muscle += grease - fat[i]
            grease = fat[i]
        fat[i] -= grease
        lean[i] -= muscle


@njit(cache=True)
def banks(wet, ny, nx):
    """Which piece of ground each cell belongs to, pieces being parted by water. Water is of no piece, -1."""
    bank, todo = np.full(ny * nx, -1, np.int64), np.empty(ny * nx, np.int64)
    pieces = 0
    for c0 in range(ny * nx):
        if wet[c0] > 0 or bank[c0] >= 0:
            continue
        bank[c0], todo[0], left = pieces, c0, 1
        while left:
            left -= 1
            c = todo[left]
            y, x = c // nx, c % nx
            for e, ok in ((c - 1, x > 0), (c + 1, x < nx - 1), (c - nx, y > 0), (c + nx, y < ny - 1)):
                if ok and wet[e] <= 0 and bank[e] < 0:
                    bank[e], todo[left] = pieces, e
                    left += 1
        pieces += 1
    return bank


@njit(cache=True, inline="always")
def _note(row, c, why, food, cold, walk, luck, score, water):
    row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7] = c, why, food, cold, walk, luck, score, water


@njit(cache=True, inline="always")
def _set_out(row, start, how, walk):
    row[0], row[3], row[11] = start, how, walk


@njit(cache=True, inline="always")
def _day_end(row, first, second, mother, kg, fat_share, eaten, milk, upkeep, cold, womb, suckling, net, laid):
    """Closes the day's account: what the body lost or gained but for walking, `laid`, against the energy left over, `net`."""
    row[1], row[2], row[4], row[5], row[6], row[7], row[8], row[9], row[10] = first, second, mother, kg, fat_share, eaten, milk, upkeep, cold
    row[12], row[13], row[14], row[15] = womb, suckling, net - laid, laid - row[11]


@njit(cache=True, nogil=True)
def month(s, seed, day0, doy0, days, A, n, next_id, land, food, stock, eaten, presence, book, food_book, log, tell):
    """All days of one month, in place. A holds the animal columns in the order of herd.COLS, with room for births.
    Returns (n, next_id, number of deaths written to log), or n = -1 if the room ran out.
    tell: the animal whose days are written down, or -1, and where to (diary.Diary)."""
    told, told_places, told_days = tell
    ident, dam, mother, group, sex, born, lean, fat, frame, conceived, womb, calf, hx, hy, cell, alive, owed = A
    ny, nx, size, shelter, walkable, path, trips, wet, swim, swims, seen = land  # path: metres of walking each trip is worth, from cell to cell, or empty
    paths, water = path.size > 0, wet.size > 0  # swim: willingness at 200 m, its fall with width, stags over hinds, the month's part, drowned a km, way round m
    growth, loss, into, digest, gutf, air, h, twig, over, snow, thorn, ready = food
    C, K = stock.shape
    ha = size * size / 1e4
    J = 1e6
    half = 0.5 if s.one_day else 1.0  # of a day's biting, in each of two places
    # per cell: g of a food that fills one share of the gut, MJ in it, and the foods in order of that
    per_gut, worth, keep_day = np.empty((C, K)), np.empty((C, K)), np.empty((C, K))
    order = np.empty((C, K), np.int64)
    for c in range(C):
        for k in range(K):
            per_gut[c, k] = gutf[k] * (digest[c, k] / 0.45) ** s.gut_quality
            worth[c, k] = per_gut[c, k] * digest[c, k] * s.me * 1e-3
            keep_day[c, k] = (1 - loss[c, k]) ** (1.0 / days)
        order[c] = np.argsort(-worth[c])
    share, part, first = np.empty((C, K)), np.zeros((C, K)), -1
    asked = np.zeros((C, K), np.int64)
    m = len(ident)
    req = np.zeros((m, 2, K), np.int64)
    spots = np.zeros((m, 2), np.int64)
    look, toll = np.empty(s.looks + 1, np.int64), np.empty(s.looks + 1)
    fill = np.empty((2, K))
    W, FS, G, chill, milk, base = np.zeros(m), np.zeros(m), np.zeros(m), np.zeros(m), np.zeros(m, np.int64), np.zeros(m)
    bank = seen[3] if water else np.zeros(C, np.int64)  # a hind needs a stag on her own piece of ground
    sires = np.zeros(max(bank.max(), 0) + 1, np.int64)
    # who crosses water only with its mother: her place in the columns, or -1
    lead = np.full(m, -1, np.int64)
    if water and s.party > 0:
        by = np.argsort(ident[:n])
        for i in range(n):
            if dam[i] >= 0:
                k = np.searchsorted(ident[:n][by], dam[i])
                if k < n and ident[by[k]] == dam[i]:
                    lead[i] = by[k]
    # hinds a year old and over per km2 of land about each square this month, over the number at which calves die at `frail`
    block, hinds = max(1, int(s.crowd_m / size)), np.ones(1)
    if s.frail_at > 0:
        hinds = np.zeros(((ny + block - 1) // block) * ((nx + block - 1) // block))
        ground = np.zeros(len(hinds))
        for c in range(C):
            ground[c // nx // block * ((nx + block - 1) // block) + c % nx // block] += bank[c] >= 0
        for i in range(n):
            if alive[i] and sex[i] == 0 and day0 - born[i] >= 365:
                r, c = cell[i] // nx // block, cell[i] % nx // block
                hinds[r * ((nx + block - 1) // block) + c] += 1e6 / (size * size) / s.frail_at
        hinds /= np.maximum(ground, 1.0)
    due = np.empty(m, np.int64)
    dead = 0
    away = owed < 0
    swam = np.maximum(owed, 0.0)  # m, since the last count of deaths
    spots[:n, 1] = cell[:n]  # where each was last
    for d in range(days):
        day = day0 + d
        doy = (doy0 + d) % 365
        sun = np.cos(2 * np.pi * (doy - 172) / 365)
        keep = 0.5 * (s.keep_summer + s.keep_winter) + 0.5 * (s.keep_summer - s.keep_winter) * sun
        gut = s.gut + s.gut_swing * sun
        # food grows and dies back; what a full day's grazing is worth in each cell
        for c in range(C):
            for k in range(K):
                g = growth[c, k] // days + (growth[c, k] % days if d == 0 else 0)
                stock[c, k] += g
                food_book[0, k] += g
            for k in range(K):
                gone = stock[c, k] - np.int64(stock[c, k] * keep_day[c, k])
                stock[c, k] -= gone
                food_book[1, k] += gone
                if into[k] >= 0:
                    stock[c, into[k]] += gone
                    food_book[0, into[k]] += gone
            for k in range(K):
                share[c, k] = s.bite / per_gut[c, k] * max(0.0, min(1.0, (stock[c, k] * 1e-6 / (ha * over[c, k]) - s.leave) / (s.full - s.leave)))
                if k == twig:
                    share[c, k] = s.bite / per_gut[c, k] * stock[c, k] * 1e-6 / (stock[c, k] * 1e-6 + s.twig_half * ha)
                if k == thorn:
                    kg = stock[c, k] * 1e-6 / ha
                    share[c, k] = 0.0 if s.bramble == 0 else ready * s.bite / per_gut[c, k] * (kg / (kg + s.twig_half) if s.bramble == 1 else _bitten(s, kg, s.half_live))
                asked[c, k] = 0
            if s.thin > 0:
                _thin(c, K, stock, share, per_gut, into, h, twig, s, ha, over)
            if s.sward > 0:
                first = _sward(c, K, stock, share, worth, order, per_gut, digest, part, into, h, twig, s, ha, s.sward * ((s.sward_june or s.sward) / s.sward) ** (0.5 + 0.5 * sun), over)
            lies = snow[c if snow.shape[0] > 1 else 0, d]
            if lies > 0:
                for k in range(K):
                    if k != twig:
                        share[c, k] *= under_snow(s, lies, s.shrub_tall if k == h else 0.0)
        # bodies as they stand this morning
        sires[:] = 0
        for i in range(n):
            milk[i] = 0
            if not alive[i]:
                continue
            age = day - born[i]
            years = age / 365.0
            kg_fat = fat[i] / (s.fat_j * J)
            w = lean[i] / (s.lean_j * J) + kg_fat
            fs = kg_fat / w
            W[i], FS[i] = w, fs
            w75 = w**0.75
            g = gut * w75 * (w / 74.0) ** s.gut_size * max(0.0, 1 - (fs / s.fat_max) ** 4)
            g *= 1 + (s.young_gut - 1) * max(0.0, min(1.0, 2 - years))
            if years > s.teeth_age:
                g *= max(0.2, 1 - s.teeth * (years - s.teeth_age))
            if age < 150:
                g *= max(0.0, (age - 20) / 130)
            if calf[i] >= 0:
                g *= 1 + s.milk_gut * _milk(day - born[calf[i]], s)
            if conceived[i] >= 0:
                g *= 1 + s.womb_gut * max(0.0, min(1.0, (day - conceived[i] - 130) / 80))
            if sex[i] == 1 and years >= s.sire_age:
                if bank[cell[i]] >= 0:
                    sires[bank[cell[i]]] += 1
                if years >= s.rut_age and s.rut_from <= doy < s.rut_to:
                    g *= s.rut_eat
            G[i] = g
            base[i] = max(min(keep, s.keep_least), keep * (1 - s.thrift * (1 - min(1.0, fs / s.thrift_fat))))
            if s.vary > 0:
                a, b = _pair(draw(seed, ident[i], 0, 60), draw(seed, ident[i], 0, 61))
                base[i] *= np.exp(s.vary * a)
            chill[i] = w75 * max(0.0, s.heat * (s.warm - air[0]) * w**-0.25 - max(base[i], s.heat * (s.warm - air[0]) * s.hardy**-0.25))
        for i in range(n):
            if alive[i] and calf[i] >= 0:
                j = calf[i]
                can = s.milk_peak * s.milk_j * _milk(day - born[j], s) * max(s.milk_least, min(1.0, FS[i] / s.milk_fat)) * min(1.2, W[i] / 70)
                want = max(0.0, base[j] * W[j] ** 0.75 + 8.0)
                milk[j] = np.int64(min(can, want) * J)
        # a party goes over whole: the bound follow the morning after
        if water and s.party > 0:
            for i in range(n):
                j = lead[i]
                if j < 0 or not alive[i] or mother[i] >= 0:
                    continue
                if not alive[j] or not (day - born[i] < 730 or (s.party > 1 and sex[i] == 0)):
                    lead[i] = -1
                elif bank[cell[i]] != bank[cell[j]]:
                    wide = width(seen, wet, ny, nx, size, cell[i], cell[j], swim[5])
                    swam[i] += wide
                    swims[sex[i], min(int(wide / 50), swims.shape[1] - 1)] += 1
                    cell[i], spots[i, 0], spots[i, 1] = cell[j], cell[j], cell[j]
        # where to
        for i in range(n):
            if not alive[i] or mother[i] >= 0:
                continue
            sd = (s.range_m if sex[i] == 1 else s.range_f) / 2.4477
            c0 = cell[i]
            telling, none = ident[i] == told, np.nan
            x0, y0 = (c0 % nx + 0.5) * size, (c0 // nx + 0.5) * size
            best, bc, bq = -1e300, c0, 0
            able = W[i] ** 0.75 / max(G[i], 1e-9)
            for q in range(s.looks + 1):
                c, dist = c0, 0.0
                look[q] = -1
                if q > 0:
                    a, b = _pair(draw(seed, ident[i], day, 3 * q), draw(seed, ident[i], day, 3 * q + 1))
                    jx, jy = int(np.floor((hx[i] + sd * a) / size)), int(np.floor((hy[i] + sd * b) / size))
                    if jx < 0 or jy < 0 or jx >= nx or jy >= ny:
                        away[i] |= s.open >= 2 and FS[i] < s.leave_fat and day - born[i] > s.follow_days
                        if telling:
                            _note(told_places[d, 0, q], -1, OFF_MAP, none, none, none, none, none, none)
                        continue
                    if not walkable[jy * nx + jx]:
                        if telling:
                            _note(told_places[d, 0, q], jy * nx + jx, NOT_WALKABLE, none, none, none, none, none, none)
                        continue
                    c = jy * nx + jx
                    dist = path[c0, c] if paths else np.hypot((jx + 0.5) * size - x0, (jy + 0.5) * size - y0)
                    if not np.isfinite(dist):
                        if telling:
                            _note(told_places[d, 0, q], c, NO_WAY, none, none, none, none, none, none)
                        continue
                    if water:
                        wide = width(seen, wet, ny, nx, size, c0, c, swim[5])
                        if wide > 0 and ((lead[i] >= 0 and bank[c] != bank[c0]) or draw(seed + 7919, ident[i], day, q) > _willing(wide, swim, sex[i])):
                            if telling:
                                _note(told_places[d, 0, q], c, BOUND if lead[i] >= 0 and bank[c] != bank[c0] else REFUSED, none, none, none, none, none, wide)
                            continue
                u = draw(seed, ident[i], day, 3 * q + 2)
                look[q] = c
                toll[q] = _cold(s, i, c, c, air, chill, W, base, shelter) + s.fickle * np.log(-np.log(u))
                gets = _feed(c, c, K, order, share, worth, fill, able) * G[i]
                score = gets - toll[q] - s.walk * W[i] * dist
                if telling:
                    cold = _cold(s, i, c, c, air, chill, W, base, shelter)
                    wide = width(seen, wet, ny, nx, size, c0, c, swim[5]) if water and c != c0 else 0.0
                    _note(told_places[d, 0, q], c, WEIGHED, gets, -cold, -s.walk * W[i] * dist, cold - toll[q], score, wide)
                if score > best:
                    best, bc, bq = score, c, q
            away_at = -1
            if s.trips_f > 0 or s.trips_m > 0:
                away_at = _trip(s, seed, ident[i], sex[i], day, hx[i], hy[i], (ny, nx, size, walkable, c0), wet, swim, seen)
                if away_at >= 0 and ((paths and not np.isfinite(path[c0, away_at])) or (lead[i] >= 0 and bank[away_at] != bank[c0])):
                    away_at = -1
                if away_at >= 0:
                    bc = away_at
            # a second place that day, if topping up there pays
            x1, y1 = (bc % nx + 0.5) * size, (bc // nx + 0.5) * size
            gets = _feed(bc, bc, K, order, share, worth, fill, able) * G[i]
            alone = gets - toll[bq]
            c2 = bc
            if telling and away_at < 0:
                cold = _cold(s, i, bc, bc, air, chill, W, base, shelter)
                _note(told_places[d, 1, s.looks + 1], bc, WEIGHED, gets, -cold, 0.0, cold - toll[bq], alone, 0.0)
            for q in range(s.looks + 1):
                c = look[q]
                if away_at >= 0 or c < 0 or c == bc:
                    if telling and away_at < 0 and c >= 0:
                        _note(told_places[d, 1, q], c, SAME, none, none, none, none, none, 0.0)
                    continue
                if water:
                    wide = width(seen, wet, ny, nx, size, bc, c, swim[5])
                    if wide > 0 and ((lead[i] >= 0 and bank[c] != bank[bc]) or draw(seed + 7919, ident[i], day, 32 + q) > _willing(wide, swim, sex[i])):
                        if telling:
                            _note(told_places[d, 1, q], c, BOUND if lead[i] >= 0 and bank[c] != bank[bc] else REFUSED, none, none, none, none, none, wide)
                        continue
                dist = path[bc, c] if paths else np.hypot((c % nx + 0.5) * size - x1, (c // nx + 0.5) * size - y1)
                gets = _feed(bc, c, K, order, share, worth, fill, able * half) * G[i]
                score = gets - 0.5 * (toll[bq] + toll[q]) - s.walk * W[i] * dist
                if telling:
                    cold = _cold(s, i, bc, c, air, chill, W, base, shelter)
                    wide = width(seen, wet, ny, nx, size, bc, c, swim[5]) if water else 0.0
                    _note(told_places[d, 1, q], c, WEIGHED, gets, -cold, -s.walk * W[i] * dist, cold - 0.5 * (toll[bq] + toll[q]), score, wide)
                if score > alone:
                    alone, c2 = score, c
            how = TRIP if away_at >= 0 else TOPPED if c2 != bc else STAYED
            heath = first >= 0 and h >= 0 and draw(seed, ident[i], day, 33) < s.heath_days * (0.5 - 0.5 * sun)
            if (s.heath_mix > 0 or heath) and h >= 0 and away_at < 0:  # a mixed diet: the second place is the best heather it thought of
                for q in range(s.looks + 1):
                    c = look[q]
                    if c < 0 or share[c, h] <= max(share[bc, h], share[c2, h]):
                        continue
                    if water:
                        wide = width(seen, wet, ny, nx, size, bc, c, swim[5])
                        if wide > 0 and ((lead[i] >= 0 and bank[c] != bank[bc]) or draw(seed + 7919, ident[i], day, 32 + q) > _willing(wide, swim, sex[i])):
                            continue
                    if not paths or np.isfinite(path[bc, c]):
                        c2, how = c, HEATHER
            last = spots[i, 1]
            cell[i], spots[i, 0], spots[i, 1] = bc, bc, c2
            if water:
                for a, b in ((last, bc), (bc, c2)):  # from its last place, so the way back counts
                    wide = width(seen, wet, ny, nx, size, a, b, swim[5]) if a != b else 0.0
                    if wide > 0:
                        swam[i] += wide
                        swims[sex[i], min(int(wide / 50), swims.shape[1] - 1)] += 1
            if paths:
                gone = path[c0, bc] + path[bc, c2]
                trips[c0, bc] += 1
                trips[bc, c2] += 1
            else:
                gone = np.hypot(x1 - x0, y1 - y0) + np.hypot((c2 % nx + 0.5) * size - x1, (c2 // nx + 0.5) * size - y1)
            cost = min(np.int64(s.walk * W[i] * gone * J), fat[i])
            fat[i] -= cost
            book[WALK] += cost
            if telling:
                _set_out(told_days[d], c0, how, cost / J)
            if away_at < 0:
                hx[i] += s.drift * (x1 - hx[i])
                hy[i] += s.drift * (y1 - hy[i])
        # asking
        for i in range(n):
            if not alive[i]:
                continue
            if mother[i] >= 0:
                j = mother[i]
                if ident[i] == told:
                    _set_out(told_days[d], cell[i], FOLLOWED, 0.0)
                cell[i], hx[i], hy[i], spots[i, 0], spots[i, 1] = cell[j], hx[j], hy[j], spots[j, 0], spots[j, 1]
            if mother[i] >= 0:
                swam[i] = swam[mother[i]]
            a, b = spots[i, 0], spots[i, 1]
            presence[a] += 1
            presence[b] += 1
            able = W[i] ** 0.75 / max(G[i], 1e-9) * (half if a != b else 1.0)
            _feed(a, b, K, order, share, worth, fill, able)
            if s.early > 0 and h >= 0:
                all_a, all_b = 0, 0  # herbage as the pasture was measured: grasses, and the litter they die into
                for k in range(K):
                    if k != h and (k == 0 or into[k] >= 0 or (into == k).any()):
                        all_a, all_b = all_a + stock[a, k], all_b + stock[b, k]
                _early(a, b, K, order, share, per_gut, fill, able, max(all_a, all_b) * 1e-6 / ha, h)
            if s.heath_mix > 0 and h >= 0:
                _browse(a, b, K, share, worth, fill, able, s.heath_mix, h)
            who = i if mother[i] < 0 else mother[i]  # young go with her
            if first >= 0 and h >= 0 and draw(seed, ident[who], day, 33) < s.heath_days * (0.5 - 0.5 * sun):
                _heath(a, b, share, worth, fill, able, first, h)
            if thorn >= 0 and s.bramble > 0:
                mix = s.twig_mix
                if s.bramble == 2:
                    c = a if share[a, thorn] >= share[b, thorn] else b
                    green = 0
                    for k in range(K):
                        if into[k] >= 0:
                            green += stock[c, k]
                    mix = stock[c, thorn] / max(green, 1)
                _browse(a, b, K, share, worth, fill, able, mix * ready, thorn)
            if twig >= 0:
                _browse(a, b, K, share, worth, fill, able, s.twig_mix, twig)
            if first >= 0:  # the stand's mouthfuls, by kind
                for q in range(2):
                    whole = fill[q, first]
                    fill[q, first] = 0.0  # where no live grass is left the dead takes it all
                    for k in range(K):
                        if part[spots[i, q], k] > 0:
                            fill[q, k] = whole * part[spots[i, q], k]
            for q in range(2):
                for k in range(K):
                    c = spots[i, q]
                    r = np.int64(fill[q, k] * per_gut[c, k] * G[i] / 0.93 * 1000)
                    req[i, q, k] = r
                    asked[c, k] += r
        # eating and spending
        for i in range(n):
            if not alive[i]:
                continue
            years = (day - born[i]) / 365.0
            gain = np.int64(0)
            for q in range(2):
                c = spots[i, q]
                for k in range(K):
                    if asked[c, k] > stock[c, k]:
                        req[i, q, k] = np.int64(req[i, q, k] * (stock[c, k] / asked[c, k]) * (1 - 1e-15))
                    gain += np.int64(req[i, q, k] * 0.93 * digest[c, k] * s.me)
            rut = sex[i] == 1 and years >= s.rut_age and s.rut_from <= doy < s.rut_to
            k1 = np.int64(base[i] * W[i] ** 0.75 * (s.rut_keep if rut else 1.0) * J)
            k2 = np.int64(_cold(s, i, spots[i, 0], spots[i, 1], air, chill, W, base, shelter) * J)
            book[EATEN] += gain
            book[KEEP] += k1
            book[COLD] += k2
            net = gain - k1 - k2 + milk[i]
            grown, given, body = np.int64(0), np.int64(0), lean[i] + fat[i]
            if conceived[i] >= 0:
                bulk = (W[i] / 70) ** s.womb_size if s.womb_size > 0 else 1.0
                cost = np.int64(s.womb_end * bulk * np.exp(s.womb_rate * (day - conceived[i] - s.gestation)) * J)
                kept = np.int64(cost * s.womb_kept)
                womb[i] += kept
                book[WOMB_HEAT] += cost - kept
                net -= cost
                grown = cost
            if calf[i] >= 0:
                cost = np.int64(milk[calf[i]] / s.milk_eff)
                book[MILK_HEAT] += cost - milk[calf[i]]
                net -= cost
                given = cost
            _lay(s, i, net, sex, lean, fat, frame, FS[i], years, sun, book, built(s, seed, ident[i]))
            if ident[i] == told:
                _day_end(told_days[d], spots[i, 0], spots[i, 1], ident[mother[i]] if mother[i] >= 0 else -1, W[i], FS[i], gain / J, milk[i] / J, k1 / J, k2 / J, grown / J,
                         given / J, net / J, (lean[i] + fat[i] - body) / J)  # fmt: skip
        for i in range(n):
            if alive[i]:
                for q in range(2):
                    c = spots[i, q]
                    for k in range(K):
                        stock[c, k] -= req[i, q, k]
                        eaten[c, k] += req[i, q, k]
                        food_book[2, k] += req[i, q, k]
        # deaths
        for i in range(n):
            if not alive[i]:
                continue
            age = day - born[i]
            kg_fat = fat[i] / (s.fat_j * J)
            fs = kg_fat / (kg_fat + lean[i] / (s.lean_j * J))
            low = lean[i] / frame[i]
            x = (fs - s.lost_lean * max(0.0, s.spare_lean - low) - s.hunger_at) / s.hunger_w
            p = 1.0 if low < s.least_lean else s.hunger / (1 + np.exp(min(x, 50.0)))
            a = s.accident_m if sex[i] == 1 else s.accident_f
            b = s.newborn if age < 30 else (s.frail if age < 365 and (doy >= 334 or doy < 120) else 0.0)
            if s.frail_at > 0 and age >= 30:
                b *= hinds[cell[i] // nx // block * ((nx + block - 1) // block) + cell[i] % nx // block]
            u = draw(seed, ident[i], day, 40)
            if mother[i] >= 0:
                away[i] = away[mother[i]]
            sunk = swam[i] > 0 and draw(seed + 7919, ident[i], day, 62) < 1 - np.exp(-swim[4] * swam[i] / 1000)
            swam[i] = 0.0
            if u >= p + a + b and not away[i] and not sunk:
                continue
            why = DROWNED if sunk else LEFT if u >= p + a + b else (HUNGER if u < p else (ACCIDENT if u < p + a else NEWBORN))
            left_j = lean[i] + fat[i] + womb[i]
            book[DEAD] += left_j
            for q, v in enumerate((day, ident[i], why, cell[i], age, sex[i], left_j, dam[i])):
                log[dead, q] = v
            dead += 1
            alive[i] = False
        for i in range(n):
            if not alive[i]:
                continue
            if calf[i] >= 0 and (not alive[calf[i]] or day - born[calf[i]] >= s.follow_days):
                calf[i] = -1
            if mother[i] >= 0 and (not alive[mother[i]] or day - born[i] >= s.follow_days):
                if alive[mother[i]]:
                    a, b = _pair(draw(seed, ident[i], day, 41), draw(seed, ident[i], day, 42))
                    hx[i], hy[i] = hx[i] + s.settle * a, hy[i] + s.settle * b
                mother[i] = -1
        # rut, leaving, births
        nd = 0
        year = day // 365
        side = max(1, int(s.crowd_m / size))
        across = (nx + side - 1) // side
        crowd = np.zeros(1)
        if (s.breed > 0 and abs(doy - s.rut_day) < 5 * s.rut_sd + 1) or s.far > 0:
            crowd = np.zeros(((ny + side - 1) // side) * across)
            for i in range(n):
                if alive[i] and day - born[i] >= 365:
                    r, c = cell[i] // nx // side, cell[i] % nx // side
                    crowd[r * across + c] += 1e6 / (size * size * min(side, ny - r * side) * min(side, nx - c * side))
        for i in range(n):
            if not alive[i]:
                continue
            age = day - born[i]
            if sex[i] == 0:
                if conceived[i] < 0 and age > 430 and bank[cell[i]] >= 0 and sires[bank[cell[i]]] > 0:
                    a, b = _pair(draw(seed, ident[i], year, 43), draw(seed, ident[i], year, 44))
                    if doy == int(np.floor(s.rut_day + s.rut_sd * a)):
                        x = (W[i] - s.conceive_kg) / s.conceive_kg_w + (FS[i] - s.conceive_fat) / s.conceive_fat_w
                        top = 1.0
                        if s.breed > 0:
                            d = crowd[cell[i] // nx // side * across + cell[i] % nx // side]
                            dry = s.yeld_at + s.yeld_crowd * d
                            x, top = (W[i] - dry) / s.yeld_w, s.yeld_top
                            if calf[i] >= 0:
                                x, top = min(x, (W[i] - s.milk_at - s.milk_crowd * d) / s.milk_w), s.milk_top
                        if draw(seed, ident[i], day, 45) < top / (1 + np.exp(-x)):
                            conceived[i] = day
                elif conceived[i] >= 0 and day - conceived[i] >= s.gestation:
                    due[nd] = i
                    nd += 1
            if s.far > 0:
                if age != s.leave_day + int(60 * draw(seed, ident[i], 0, 46)):
                    continue
                full = min(crowd[cell[i] // nx // side * across + cell[i] % nx // side] / s.far_full, 1.0)
                if draw(seed, ident[i], 0, 64) >= (s.far_f if sex[i] == 0 else 1 / (1 + np.exp(-(s.far_m + s.far_fall * (0.1 + 0.8 * full))))):
                    continue
                far = s.far_near - (s.far_empty + (s.far_crowded - s.far_empty) * full) * (s.far_hinds if sex[i] == 0 else 1.0) * np.log(draw(seed, ident[i], 0, 66))
                best, bx, by, at = -1.0, hx[i], hy[i], cell[i]
                for q in range(4):
                    turn = 2 * np.pi * draw(seed, ident[i], 0, 67 + q)
                    x, y = hx[i] + far * np.cos(turn), hy[i] + far * np.sin(turn)
                    if not (0 <= x < nx * size and 0 <= y < ny * size):
                        if s.far < 2 or (s.far > 2 and not 0 <= x < nx * size):
                            continue
                        x, y = x % (nx * size), y % (ny * size)
                    c = min(int(y // size), ny - 1) * nx + min(int(x // size), nx - 1)
                    if walkable[c] and (not paths or np.isfinite(path[cell[i], c])):
                        good = _feed(c, c, K, order, share, worth, fill, 1 / gut)
                        if good > best:
                            best, bx, by, at = good, x, y, c
                if best < 0:
                    away[i] = s.far < 2
                    continue
                if draw(seed, ident[i], 0, 65) < s.far_dies:
                    away[i] = True  # dies on the way, told among those gone
                    continue
                if water:
                    wide = width(seen, wet, ny, nx, size, cell[i], at, swim[5])
                    if wide > 0:
                        if draw(seed + 7919, ident[i], day, 51) > _willing(wide, swim, sex[i]):
                            continue
                        swam[i] += wide
                        swims[sex[i], min(int(wide / 50), swims.shape[1] - 1)] += 1
                hx[i], hy[i], cell[i], spots[i, 1] = bx, by, at, at
            elif sex[i] == 1 and age == s.leave_day + int(60 * draw(seed, ident[i], 0, 46)):
                best = -1.0
                bx, by = hx[i], hy[i]
                for q in range(4):
                    far = -s.leave_m * np.log(draw(seed, ident[i], day, 47 + 2 * q))
                    turn = 2 * np.pi * draw(seed, ident[i], day, 48 + 2 * q)
                    x, y = hx[i] + far * np.cos(turn), hy[i] + far * np.sin(turn)
                    jx, jy = int(np.floor(x / size)), int(np.floor(y / size))
                    if s.open >= 1 and not (0 <= jx < nx and 0 <= jy < ny):
                        away[i] = True  # goes tomorrow
                        best = -1.0
                        break
                    if 0 <= jx < nx and 0 <= jy < ny and walkable[jy * nx + jx] and (not paths or np.isfinite(path[cell[i], jy * nx + jx])):
                        if water:
                            wide = width(seen, wet, ny, nx, size, cell[i], jy * nx + jx, swim[5])
                            if wide > 0 and draw(seed + 7919, ident[i], day, 47 + q) > _willing(wide, swim, sex[i]):
                                continue
                        good = _feed(jy * nx + jx, jy * nx + jx, K, order, share, worth, fill, 1 / gut)
                        if good > best:
                            best, bx, by = good, x, y
                if best >= 0:
                    hx[i], hy[i] = bx, by
                    if water:
                        c = int(by // size) * nx + int(bx // size)
                        wide = width(seen, wet, ny, nx, size, spots[i, 1], c, swim[5]) if c != spots[i, 1] else 0.0
                        spots[i, 1] = c
                        if wide > 0:
                            swam[i] += wide
                            swims[sex[i], min(int(wide / 50), swims.shape[1] - 1)] += 1
                    cell[i] = int(by // size) * nx + int(bx // size)
        if n + nd > m:
            return -1, next_id, dead
        line = np.argsort(ident[due[:nd]])
        for q in range(nd):
            i = due[line[q]]
            j = n
            n += 1
            a, b = _pair(draw(seed, ident[i], day, 56), draw(seed, ident[i], day, 57))
            kg = s.birth_kg * (s.birth_least + (1 - s.birth_least) * min(1.0, FS[i] / 0.04)) * (1 + 0.08 * max(-2.5, min(2.5, a)))
            whole = kg * (0.97 * s.lean_j + 0.03 * s.fat_j) * J
            fit = min(1.0, womb[i] / whole)
            lean[j] = np.int64(fit * kg * 0.97 * s.lean_j * J)
            fat[j] = np.int64(fit * kg * 0.03 * s.fat_j * J)
            book[WOMB_HEAT] += womb[i] - lean[j] - fat[j]
            womb[i], conceived[i], calf[i] = 0, -1, j
            ident[j], dam[j], mother[j], group[j] = next_id, ident[i], i, group[i]
            next_id += 1
            sex[j] = 1 if draw(seed, ident[i], day, 58) < 0.5 else 0
            born[j], frame[j], conceived[j], womb[j], calf[j] = day, lean[j], -1, 0, -1
            hx[j], hy[j], cell[j], alive[j] = hx[i], hy[i], cell[i], True
    owed[:] = np.where(away, -1.0, swam)
    return n, next_id, dead
