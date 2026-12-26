"""How far apart hinds' winter and summer places lie: the build animals of Norway's GPS deer alone (docs/predictions.md 137).
uv run --with numba --with scipy python scripts/norway_seasons.py"""

import numpy as np
from norway_gaps import build

WINTER, SUMMER, LEAST = (0, 1, 2), (6, 7, 8), 20  # January to March, July to September; days with a place in each

if __name__ == "__main__":
    far, there = [], []
    for t, e, n, _, sex in build()[0].values():
        t = np.asarray(t, "datetime64[s]") if not np.issubdtype(np.asarray(t).dtype, np.number) else np.asarray(t).astype("int64").astype("datetime64[s]")
        day, month = t.astype("datetime64[D]"), t.astype("datetime64[M]").astype(int) % 12
        mid = []
        for part in (WINTER, SUMMER):
            ok = np.isin(month, part)
            if len(np.unique(day[ok])) >= LEAST:
                mid.append((np.median(e[ok]), np.median(n[ok])))
        if sex == "f" and len(mid) == 2:
            far.append(np.hypot(*np.subtract(*mid)))
    q = np.percentile(far, (10, 25, 50, 75, 90))
    print(f"{len(far)} hinds; km between the middles of winter and summer, at 10, 25, 50, 75, 90 %: {(q / 1000).round(1)}; under 2 km {np.mean(np.array(far) < 2000):.2f}, under 5 km {np.mean(np.array(far) < 5000):.2f}, under 10 km {np.mean(np.array(far) < 10000):.2f}")
