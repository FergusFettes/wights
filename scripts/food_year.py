"""A level herd's year by month: what stands, what is eaten, what it is worth and where that goes; hinds' fat; calves at the limit (docs/predictions.md 73).
uv run python scripts/food_year.py [old] [draw=N] [field=value of Supply or Species ...]"""

import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np
from crash_trace import KM2, WORK, start
from joint import build, draws

from wights.species import RED_DEER
from wights.standin import Supply

LAST, YEARS = 15, 45


def year(seed, supply, body):
    """Means over the last years: 12 rows of deer, standing (4), eaten a head a day (4), digestible (4), energy by use (6), fat with a calf and without; calves born to 100 deer standing in May."""
    p, h = start(seed, supply, body, {})
    rows, births = [], []
    for t in range(12 * YEARS):
        stood, n, w = h.standing.mean((0, 1)), h.n, (h.kg**0.75).sum()
        f, before, m = p.food(h.month, h.standing), h.book.copy(), t % 12
        o = h.step(f)
        if t < 12 * (YEARS - LAST):
            continue
        ate = o.eaten.sum((0, 1))
        old = (h.a["sex"] == 0) & (h.years >= 3)
        milk = h.a["calf"] >= 0
        fat = [100 * h.fat_share[old & q].mean() if (old & q).any() else np.nan for q in (milk, ~milk)]
        rows.append([n, *stood, *ate / n / 30.4, *(o.eaten * f.digest).sum((0, 1)) / np.maximum(ate, 1e-9), *((h.book - before) / 1e6 / w / 30.4)[:6], *fat])
        if m == 4:
            deer = n
        if m == 6:
            births.append(100 * (h.years < 0.25).sum() / deer)
    return np.nanmean(np.array(rows).reshape(LAST, 12, -1), 0), np.mean(births)


if __name__ == "__main__":
    args = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
    args = {k: float(v) for k, v in args.items()}
    draw = args.pop("draw", None)
    s, p = (RED_DEER, Supply()) if draw is None else build(draws()[int(draw)])
    supply = replace(p, **({"chill": 0.0} | {k: v for k, v in args.items() if k in Supply.__dataclass_fields__}))
    body = s._asdict() | ({} if "old" in sys.argv else WORK) | {k: v for k, v in args.items() if k not in Supply.__dataclass_fields__}
    with ProcessPoolExecutor(3) as pool:
        got = list(pool.map(year, (1, 2, 3), [supply] * 3, [body] * 3))
    r = np.mean([g[0] for g in got], 0)
    print("| month | deer | kg/ha: green, dead, heather, browse | kg a head a day of each | digestible, each | MJ per kg^0.75 a day: eaten, keep, cold, walk, womb, milk | fat % at its end: with a calf, without |\n|" + "---|" * 7)
    for m in range(12):
        f = lambda a, b, k: ", ".join(f"{v:.{k}f}" for v in r[m, a:b])  # noqa: E731, B023
        print(f"| {m + 1} | {f(0, 1, 0)} | {f(1, 5, 0)} | {f(5, 9, 2)} | {f(9, 13, 2)} | {f(13, 19, 2)} | {f(19, 21, 1)} |")
    mix = (r[:, 5:9] * r[:, 9:13]).sum(1) / r[:, 5:9].sum(1)
    print("digestible, all food:", ", ".join(f"{v:.2f}" for v in mix))
    print(f"deer per km2 in May: {', '.join(f'{g[0][4, 0] / KM2:.1f}' for g in got)}")
    print(f"calves to 100 deer in May: {', '.join(f'{g[1]:.0f}' for g in got)}")
