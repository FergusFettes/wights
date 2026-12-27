"""60 deer on 25 km2 of weald's plants, ten years, the working body with the winter of docs/predictions.md 97 and what is named: OUT/<draw>.npy; then few_pick.py OUT.
uv run --with "weald @ git+https://github.com/FergusFettes/weald@08528d6" python scripts/few_winter.py OUT DRAW [field=value | field_x=value ...]"""

import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from joint import build, draws, run, winter

from wights.wealdplants import WealdPlants

sys.path.insert(0, "checks")
from rum import BODY  # noqa: E402

to, i, more = Path(sys.argv[1]), int(sys.argv[2]), {k: float(v) for k, v in (a.split("=") for a in sys.argv[3:])}
to.mkdir(parents=True, exist_ok=True)
s, p = winter(*build(draws()[i]))
s = s._replace(**BODY["working"])
s = s._replace(**{k: v for k, v in more.items() if k in s._fields}, **{k[:-2]: getattr(s, k[:-2]) * v for k, v in more.items() if k.endswith("_x")})
p = replace(p, **{k: v for k, v in more.items() if k not in s._fields and not k.endswith("_x")})
np.save(to / f"{i}.npy", run(s, p, 10, 60, seed=i % 5, ground=WealdPlants))
