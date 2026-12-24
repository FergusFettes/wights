"""The bodies to go on with: draws whose hinds, 60 deer on 25 km2, grow at 0.144 a year or more (docs/predictions.md 46). Nothing else is read. uv run python scripts/few_pick.py [FOLDER]"""

import sys

import numpy as np

where = sys.argv[1] if len(sys.argv) > 1 else "out/few_weald_28d4b57"
hinds = np.array([np.load(f"{where}/{i}.npy")[2:10, 1] for i in range(40)])
rate = np.array([np.polyfit(np.arange(8), np.log(v), 1)[0] for v in np.maximum(hinds, 0.5)])
print("middle", np.median(rate).round(3), "; pass:", " ".join(map(str, np.flatnonzero(rate >= 0.144))))
print(" ".join(f"{i}:{r:.3f}" for i, r in enumerate(rate)))
