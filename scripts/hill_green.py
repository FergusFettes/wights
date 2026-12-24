"""What stands on the made-up Cairngorm hill of scripts/kept_diets.py, kg/ha by ground and month, with no deer (docs/predictions.md 70)."""

import numpy as np

from wights.herd import Land
from wights.pasture import Pasture

if __name__ == "__main__":
    print("| ground | kind | " + " | ".join("JFMAMJJASOND") + " |\n|" + "---|" * 14)
    for name, open_ in (("grassland", (1, 0, 0)), ("heath", (0, 1, 0)), ("wet", (0, 0, 1)), ("the hill", (0.11, 0.52, 0.37))):
        p = Pasture(Land(100.0, np.zeros((1, 1)), np.ones((1, 1), bool)), *map(float, open_))
        for k, kind in enumerate(("green", "dead", "heather")):
            print(f"| {name} | {kind} | " + " | ".join(f"{p.standing(m)[0, 0, k]:.0f}" for m in range(12)) + " |")
