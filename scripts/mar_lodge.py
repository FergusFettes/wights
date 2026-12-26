"""Pine seedlings at Mar Lodge as the deer were shot down (docs/predictions.md 152). The set-up alone is known here; what the seedlings did is shut.
python scripts/mar_lodge.py cover     data/raw/cover-highland/e301n785.npz: today's cover, this box alone"""

import json
import sys
from pathlib import Path

import numpy as np

PLACE, BOX = "e301n785", [301_000, 785_000, 311_000, 795_000]  # Glens Derry, Lui and Quoich; its nearest corner 15.3 km from the middle of a kept pinewood


def cover():
    sys.path[:0] = [str(Path(__file__).parent), str(Path("experiments").expanduser())]
    import cover_today as c
    from real_places import COVER
    from shut_squares import FAR, MIDDLES

    near = min(max(BOX[0] / 1000 - x, 0, x - BOX[2] / 1000) ** 2 + max(BOX[1] / 1000 - y, 0, y - BOX[3] / 1000) ** 2 for x, y in MIDDLES) ** 0.5
    if near <= FAR:
        raise ValueError(f"{near:.1f} km from a kept wood")
    kinds = dict(wood=(14, 15, 16, 17), native=(14, 16, 17), felled=(18, 24), water=(1,), grass=(5, 6), bog=(2, 3, 4))
    fine, n = c.scotland(BOX, "HLCM_2024_EUNIS_LEVEL2"), c.CELL // c.FINE
    share = {k: np.isin(fine, v).reshape(40, n, 40, n).mean((1, 3)).astype("f4") for k, v in kinds.items()}
    np.savez_compressed(COVER / f"{PLACE}.npz", head=json.dumps(dict(box=BOX, row_0="north", source="Scotland Habitat and Land Cover Map 2024, EUNIS level 2", credit=c.SAID["credit"]["scotland"])), **share)
    print(PLACE, " ".join(f"{k} {v.mean():.2f}" for k, v in share.items()))


if __name__ == "__main__":
    {"cover": cover}[sys.argv[1]](*sys.argv[2:])
