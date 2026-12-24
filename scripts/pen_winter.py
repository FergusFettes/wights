"""Stag calves on hay, and stags held short of food, in a pen from December to mid May (Suttie & Hamilton 1983; Suttie et al. 1983; docs/predictions.md 79). uv run python scripts/pen_winter.py [field=value ...]"""

import sys

import numpy as np
from crash_trace import WORK

from wights import RED_DEER, Herd
from wights.herd import Food, Land


def pen(kg, fat, age_days, digest, first=11, months=5, air=10.0, n=100, **more):
    """Kg, fat %, alive, and g organic eaten a kg^0.75 a day, by month from its start."""
    land, stock = Land(100.0, np.ones((10, 10)), np.ones((10, 10), bool)), np.full((10, 10, 1), 1e5)
    h = Herd(land, stock, 1, 12 + first, RED_DEER._replace(**(WORK | more)))
    rng = np.random.default_rng(3)
    h.add(np.ones(n, int), np.full(n, age_days), kg, fat, rng.uniform(0, 1000, n), rng.uniform(0, 1000, n))
    out = [(h.kg.mean(), 100 * h.fat_share.mean(), 1.0, np.nan)]
    for _ in range(months):
        h.put_stock(stock)
        w = (h.kg**0.75).sum()
        o = h.step(Food(("hay",), np.zeros((10, 10, 1)), np.zeros(1), np.array([-1]), np.full((10, 10, 1), digest), np.ones(1), air))
        if h.n == 0:
            break
        out.append((h.kg.mean(), 100 * h.fat_share.mean(), h.n / n, o.eaten.sum() * 930 / 30.4 / w))
    return np.array(out)


if __name__ == "__main__":
    more = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])}
    print("calves, 37.4 kg on 1 December; real by mid May 59.7 on much barley, 43.1 on hay and a little")
    for d in (0.50, 0.55, 0.60, 0.65, 0.70, 0.75):
        r = pen(37.4, 0.06, 175, d, **more)
        print(f"  digestible {d:.2f}: kg {np.round(r[:, 0], 1)} fat % {np.round(r[:, 1], 1)} alive {r[-1, 2]:.2f} g a day {np.round(r[1:, 3])}")
    print("yearling stags, 89 kg from November, held to 34.9 g dry a kg^0.75; real: weight about held (0.01 kg a day)")
    for d in (0.60, 0.70, 0.80):
        for f in (0.05, 0.10):
            r = pen(89.0, f, 510, d, first=10, months=6, bite=34.9 * 0.93 / 2, **more)  # half, as each of two places a day gives a full day of biting
            print(f"  digestible {d:.2f}, fat {f:.2f}: kg {np.round(r[:, 0], 1)} fat % {np.round(r[:, 1], 1)} alive {r[-1, 2]:.2f} g {np.round(r[1:, 3])}")
    print("yearling stags on all they want, 119 kg; real 0.05 kg a day, 51 g dry a kg^0.75")
    for d in (0.60, 0.70, 0.80):
        r = pen(115.0, 0.10, 510, d, first=10, months=6, **more)
        print(f"  digestible {d:.2f}: {(r[-1, 0] - r[0, 0]) / 182:+.2f} kg a day, g dry {r[1:, 3].mean() / 0.93:.0f}")
