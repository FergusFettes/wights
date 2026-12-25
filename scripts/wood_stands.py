"""What grass stands in the woods of wood_diet.py and oak_diet.py before any deer, by month, under trees and in the open between, kg dry per ha of that ground, and what it is worth (docs/predictions.md 112). WINTER=1 uv run python scripts/wood_stands.py"""

import numpy as np
from joint import build, draws, winter

from wights.herd import Land
from wights.pasture import Pasture

BODIES = (3, 8, 11, 12, 13, 16, 21, 25, 26, 27, 31, 32, 33, 39)
MONTHS = (9, 11, 0, 1, 2, 7)


def stands(body, floor, crowns, heath):
    s = winter(*build(draws()[body]))[1]
    s = s.__class__(**(vars(s) | {"wood": (floor, 200), "stand": 1.0, "thick": 1.0}))
    p = Pasture(Land(100.0, np.zeros((2, 2)), np.ones((2, 2), bool)), 1 - heath, heath, 0.0, supply=s)
    p.lay(np.full((2, 2), crowns))
    out = []
    for m in MONTHS:
        p.age = None
        st = p.standing(m)
        out.append((*st[0, 0, :2], *p.food(m, st).digest[0, 0, :2]))
    return np.array(out)


print("| ground | what | " + " | ".join(("Oct", "Dec", "Jan", "Feb", "Mar", "Aug")) + " |\n" + "|---" * 8 + "|")
for name, a in (("under trees, floor 800", (800, 1.0, 0.0)), ("under trees, floor 300", (300, 1.0, 0.0)), ("the open between", (800, 0.0, 0.0)), ("whole wood, floor 800, open 0.2", (800, 0.8, 0.0))):
    v = np.array([stands(b, *a) for b in BODIES])
    for k, what in enumerate(("live kg/ha", "dead kg/ha", "live digested", "dead digested")):
        q = np.median(v[:, :, k], 0)
        print(f"| {name} | {what} | " + " | ".join(f"{x:.0f}" if k < 2 else f"{x:.2f}" for x in q) + " |")
