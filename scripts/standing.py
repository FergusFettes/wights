"""What today's deer do on the kept places: scripts/arena.sh scripts/standing.py PLACE SEED [NAME]   the herd held at 10, ten years with the trees alive, one line; to out/standing/NAME-PLACE-SEED.json"""

import json
import os
import sys
from pathlib import Path

import numpy as np

from wights.arena import arena

place, seed, name = sys.argv[1], int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "now"
a = arena(place, "high", seed)
h, october, live, before, march = a.herd, [], [0, 0], None, 0
grass = float(h.standing[a.dry][:, [0, 3]].sum(-1).mean())
crowns = float(a.wood.shade()[1][a.dry].mean())
for _ in range(10):
    for m in range(12):
        if m == 10:
            who = h.a["ident"]
            if before is not None:
                live[0] += len(before)
                live[1] += int(np.isin(before, who).sum())
            october.append(h.n / a.km2)
        a.month(10.0)
        if m == 10:
            before = h.a["ident"][(h.a["sex"] == 0) & (h.years >= 2) & (h.years < 9)]
row = dict(place=place, seed=seed, weald=a.head["versions"]["weald"][:7], deer=float(np.mean(october)), prime=live[1] / max(live[0], 1), grass=grass, crowns=crowns)
out = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / "standing"
out.mkdir(parents=True, exist_ok=True)
(out / f"{name}-{place}-{seed}.json").write_text(json.dumps(row))
print(row, flush=True)
