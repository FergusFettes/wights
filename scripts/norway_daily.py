"""The build tracks thinned to a fix in about 12 hours, crossings counted as before: what an engine that places a deer twice a day should give.

uv run --with numba --with scipy python scripts/norway_daily.py     needs norway_water.py"""

import numba as nb
import numpy as np
from norway_crossings import clean, judge, on_map
from norway_gaps import PART, build

STEP, SLACK = 12.0, 2.1  # hours

if __name__ == "__main__":
    nb.set_num_threads(2)
    g = np.load("out/norway/water.npz")
    deer = on_map(build()[0], g["water"])
    sex = np.array([v[4] for v in deer.values()])
    rng = np.random.default_rng(0)
    n, years = np.zeros((len(deer), 5)), np.zeros(len(deer))
    widths = (50, 200, 500, 1000, 2000)
    for k, (t, e, north, *_) in enumerate(deer.values()):
        t, e, north, _ = clean(t, e, north, g["water"])
        for start in range(0, 12, 3):  # four ways of thinning, their mean taken
            want = t[0] + 3600 * np.arange(start, (t[-1] - t[0]) / 3600, STEP)
            i = np.searchsorted(t, want).clip(1, len(t) - 1)
            i = np.unique(np.where(want - t[i - 1] < t[i] - want, i - 1, i))
            hours = np.diff(t[i]) / 3600
            ok = np.abs(hours - STEP) <= SLACK
            s = np.c_[e[i][:-1], north[i][:-1], e[i][1:], north[i][1:]][ok]
            years[k] += hours[ok].sum() / 8766 / 4
            if len(s):
                w = judge(g["water"], g["lines"], s)[1]
                n[k] += [(w >= lo).sum() / 4 for lo in widths]
    np.savez(f"out/norway/daily_{PART}.npz", n=n, years=years, sex=sex)
    print("deer-years", {x: years[sex == x].sum().round(1) for x in "fm"})
    pick = rng.integers(0, len(deer), (2000, len(deer)))
    for q, lo in enumerate(widths):
        r = 1000 * n[pick, q].sum(1) / years[pick].sum(1)
        print(f"{lo} m or more: hinds {1000 * n[sex == 'f', q].sum() / years[sex == 'f'].sum():.0f}, stags {1000 * n[sex == 'm', q].sum() / years[sex == 'm'].sum():.0f}, both {1000 * n[:, q].sum() / years.sum():.0f} "
              f"({np.percentile(r, 5):.0f} to {np.percentile(r, 95):.0f}) in 1,000 deer-years; {n[:, q].sum():.0f} crossings by {(n[:, q] > 0).sum()} animals")
