"""Hinds in a pen on elk's three diets, late June to November, as much as they will eat (Cook et al. 2004; docs/predictions.md 73). uv run python scripts/pen.py [field=value ...]"""

import sys

import numpy as np
from crash_trace import WORK

from wights import RED_DEER, Herd
from wights.herd import Food, Land

ME = 4.184 * 0.82 / (0.93 * 15.7)  # digestible share of organic matter for a kcal digestible energy in a g dry
DIETS = {"high": (3.0, 3.0, 3.0, 3.0), "medium": (2.9, 2.78, 2.72, 2.66), "low": (2.65, 2.5, 2.42, 2.34)}  # July to October, fig. 3B, 1996
ELK = {"high": "14 to 15", "medium": "10", "low": "6 to 8"}
SPRING = 3.0  # what all had to late June


def pen(diet, n=200, **more):
    """By month from June: kg, fat % and kg organic matter a day of hinds with a calf and without; the calves' kg."""
    land = Land(100.0, np.ones((10, 10)), np.ones((10, 10), bool))
    stock = np.full((10, 10, 1), 1e5)
    h = Herd(land, stock, 1, 12 + 5, RED_DEER._replace(**(WORK | more)))
    rng = np.random.default_rng(3)
    h.add(np.zeros(n, int), np.full(n, int(5.4 * 365)), 76.0, 0.07, rng.uniform(0, 1000, n), rng.uniform(0, 1000, n))
    h.a["conceived"][: n // 2] = 285
    out = []
    for m in range(5, 11):
        kcal = SPRING if m == 5 else DIETS[diet][min(m, 9) - 6]
        h.put_stock(stock)
        d = np.full((10, 10, 1), kcal * ME)
        o = h.step(Food(("hay",), np.zeros((10, 10, 1)), np.zeros(1), np.array([-1]), d, np.ones(1), 12.0))
        old = h.years > 3
        milk = old & (h.a["calf"] >= 0)
        dry = old & (h.a["dam"] < 0) & ~milk & (h.a["ident"] >= n // 2)
        out.append([v for q in (milk, dry) for v in (h.kg[q].mean(), 100 * h.fat_share[q].mean())] + [h.kg[h.years < 1].mean(), o.eaten.sum() * 0.93 / 30.4 / (h.kg**0.75).sum() * 1000])
    return np.array(out)


if __name__ == "__main__":
    more = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])}
    print("| diet | elk, with a calf, fat % | ours, with a calf, end of June to October | without | kg with a calf | calf, kg, end of October | g organic a kg^0.75 a day, all |\n|" + "---|" * 7)
    for d in DIETS:
        r = pen(d, **more)[:5]
        f = lambda c, k=0: ", ".join(f"{v:.{k}f}" for v in r[:, c])  # noqa: E731, B023
        print(f"| {d} | {ELK[d]} | {f(1, 1)} | {f(3, 1)} | {f(0)} | {r[-1, 4]:.0f} | {f(5)} |")
