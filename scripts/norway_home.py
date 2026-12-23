"""How far a deer's days fall from the middle of its month, Norwegian build animals only: metres, by season. One fix a day.
uv run --with numba --with scipy python scripts/norway_home.py     the engine's own: a normal cloud, hinds 461 m on each axis, so half within 543 m and nine in ten within 989"""

import numpy as np
from norway_gaps import build

if __name__ == "__main__":
    out = {}
    for name, v in build()[0].items():
        t, e, n, sex = np.asarray(v[0], float), np.asarray(v[1]), np.asarray(v[2]), v[4]
        o = np.argsort(t)
        t, e, n = t[o], e[o], n[o]
        day = (t // 86400).astype(int)
        i = np.unique(day, return_index=True)[1]
        day, e, n = day[i], e[i], n[i]
        date = day.astype("datetime64[D]").astype("datetime64[M]").astype(int)
        for m in np.unique(date):
            k = date == m
            if k.sum() < 20:
                continue
            d = np.hypot(e[k] - np.median(e[k]), n[k] - np.median(n[k]))
            season = ("winter", "spring", "summer", "autumn")[((m % 12) + 1) % 12 // 3]
            out.setdefault((sex, season), {}).setdefault(name, []).append(np.quantile(d, (0.25, 0.5, 0.75, 0.9)))
    for (sex, season), a in sorted(out.items()):
        per = np.array([np.median(x, 0) for x in a.values()])
        print(f"{'hinds' if sex == 'f' else 'stags'} {season:7s} {len(per):3d} animals, {sum(map(len, a.values())):4d} months: a quarter, half, three quarters, nine in ten of days within {np.median(per, 0).round().astype(int)} m; half within, by animal 10 to 90 %: {np.quantile(per[:, 1], (0.1, 0.9)).round().astype(int)}")
