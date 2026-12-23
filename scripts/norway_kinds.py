"""Long moves of the Norwegian build deer by kind: trips, seasonal grounds, not back (docs/predictions.md 31). uv run --with numba --with scipy python scripts/norway_kinds.py"""

import numpy as np
from norway_crossings import clean, on_map
from norway_gaps import PART, build

FAR, NEAR, HALF, LONG = 2000.0, 1000.0, 15, 300  # m from home, m to be back, days each side, days watched

if __name__ == "__main__":
    water = np.load("out/norway/water.npz")["water"]
    deer = on_map(build()[0], water)
    rows, trips = [], []
    for k, (t, e, n, _, sex) in enumerate(deer.values()):
        t, e, n, _ = clean(t, e, n, water)
        day = (t // 86400).astype(int)
        days = np.unique(day)
        x = np.array([(np.median(e[day == d]), np.median(n[day == d])) for d in days])
        home = np.array([np.median(x[np.abs(days - d) <= HALF], axis=0) for d in days])
        off = np.hypot(*(x - home).T)
        i = 0
        while i < len(days):
            if off[i] < FAR:
                i += 1
                continue
            j = i
            while j + 1 < len(days) and off[j + 1] >= FAR:
                j += 1
            if i > 0 and j + 1 < len(days) and days[j + 1] - days[i - 1] <= HALF:
                trips.append((k, sex == "m", days[j + 1] - days[i - 1] - 1, off[i:j + 1].max(), int(days[i] / 30.4375 % 12)))
            i = j + 1
        start = np.median(home[days < days[0] + HALF], axis=0)
        gone = np.hypot(*(home - start).T)
        moved = gone >= FAR
        back = moved.any() and (gone[np.argmax(moved):] < NEAR).any()
        rows.append((sex == "m", days[-1] - days[0], len(days), moved.any(), back, gone.max(), gone[-1]))
    r, tr = np.array(rows, float), np.array(trips, float)
    for s, name in ((0, "hinds"), (1, "stags")):
        a = r[r[:, 0] == s]
        for what, b in (("all", a), (f"watched {LONG} days or more", a[a[:, 1] >= LONG])):
            m = b[b[:, 3] == 1]
            print(f"{name}, {what}: {len(b)}, middle watch {np.median(b[:, 1]):.0f} days; changed ground {len(m)}, back {int(m[:, 4].sum())}, not back while watched {int((m[:, 4] == 0).sum())}; "
                  f"how far, km, middle and nine in ten {np.percentile(m[:, 5], (50, 90)).round(-2) / 1000 if len(m) else '-'}")
        q = tr[tr[:, 1] == s]
        years = a[:, 2].sum() / 365.25
        print(f"  trips {len(q)} by {len(np.unique(q[:, 0]))} of {len(a)}, {len(q) / years:.1f} a deer-year; days {np.percentile(q[:, 2], (50, 90))}; km from home {(np.percentile(q[:, 3], (50, 90, 99)) / 1000).round(1)}; by month {np.bincount(q[:, 4].astype(int), minlength=12)}")
    np.savez(f"out/norway/kinds_{PART}.npz", deer=r, trips=tr)
