"""60 deer on 25 km2 of weald's plants, ten years, for draws FROM to TO of scripts/joint.py (docs/predictions.md 46): out/few_weald_28d4b57/<draw>.npy
uv run --with "weald @ git+https://github.com/FergusFettes/weald@08528d6" python scripts/few_weald.py FROM TO [HEATH_MIX [DIET [FRAIL_X ONE_DAY [NEWBORN]]]]"""

import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from joint import build, draws, run

from wights.wealdplants import WealdPlants

mix = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
diet = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
frail_x, one_day = (float(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (1.0, 0)
newborn = float(sys.argv[7]) if len(sys.argv) > 7 else 0.0064
to = Path("out/few_weald_28d4b57" + (f"_heath{mix:g}" if mix else "") + ("_diet" if diet else "") + (f"_frail{frail_x:g}_day{one_day}" if len(sys.argv) > 6 else "") + (f"_newborn{newborn:g}" if newborn != 0.0064 else ""))
to.mkdir(parents=True, exist_ok=True)
D = draws()
for i in range(int(sys.argv[1]), int(sys.argv[2])):
    s, p = build(D[i])
    np.save(to / f"{i}.npy", run(s._replace(heath_mix=mix, frail=s.frail * frail_x, one_day=one_day, newborn=newborn), replace(p, diet=diet), 10, 60, seed=i % 5, ground=WealdPlants))
