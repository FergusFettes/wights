"""How much of the real woods' ground weald's bracken is on when their runs begin and when they end (docs/predictions.md 140): the ground alone, no mouths, trees standing still.
python scripts/real_bracken.py PLACE ...     a line each to out/real/bracken.csv: ground it is on at the start, after 10 years and after 40; grass and heather grown in the first and the last ten years, kg per ha"""

import os
import sys

os.environ["COVER"] = "today"
import numpy as np
import open_hill
from real_woods import OUT

for place in sys.argv[1:]:
    a = open_hill.open_hill(place, 1, "low")[0]
    p = a.plants
    p.next = None
    a.greet()
    b = list(p.plants.model.gl_names).index("bracken")
    on = lambda: float((np.asarray(p.state["gl_here"], float)[..., b] * p.frac).sum(-1)[a.dry].mean())  # noqa: B023, E731
    rows, stock = [on()], p.standing()
    grew = []
    for y in range(40):
        g = sum(np.asarray(p.food(12 * y + m, stock).growth)[a.dry].mean(0) for m in range(12))
        grew.append((g[0], g[2]))
        if y in (9, 39):
            rows.append(on())
    first, last = np.mean(grew[:10], 0), np.mean(grew[-10:], 0)
    line = ",".join([place, *(f"{v:.3f}" for v in rows), *(f"{v:.0f}" for v in (*first, *last))])
    with open(OUT / "bracken.csv", "a") as f:
        f.write(line + "\n")
    print(line, flush=True)
