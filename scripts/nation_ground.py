"""Shares of grassland, heath and wet ground by km2 over Britain, from wold's national store, as the 1 km deer read ground. Run with wold's own Python:
<wold>/.venv/bin/python scripts/nation_ground.py STORE OUT.npz     STORE holds open/manifest.json (its licence, not its ground)
Rows from the north, columns from the west. No trees: wold serves none. The rule is assumed: a class is wet by its wetness; what is dry is
grassland at base status 0.9 and more, heath at 0.1 and less, a mix between, the two values weald's greens and heath are given in wealdplants.py."""

import sys

import numpy as np
from wold.store import fetch

GREENS, HEATH = 0.9, 0.1

if __name__ == "__main__":
    t = fetch((0, 0, 660_000, 1_230_000), "open", sys.argv[1])
    f, water = t.fields, [c["name"] for c in t.classes].index("water")
    share = np.nan_to_num(f["site_fraction[class]"]).astype(float) * np.nan_to_num(f["land_fraction"])[..., None]
    share[..., water] = 0
    wet = np.clip(np.nan_to_num(f["wetness_rescaled[class]"]), 0, 1)
    base = np.where(np.isfinite(f["base_status[class]"]), f["base_status[class]"], 0.5)
    good = np.clip((base - HEATH) / (GREENS - HEATH), 0, 1)
    cover = np.stack([(share * a).sum(-1) for a in ((1 - wet) * good, (1 - wet) * (1 - good), wet)], -1)
    np.savez_compressed(sys.argv[2], cover=cover.astype("f4"), land=share.sum(-1).astype("f4"))
    n = (cover.sum(-1) > 0).sum()
    print(f"{n:,} cells with land, {cover.sum():,.0f} km2: grassland {cover[..., 0].sum() / cover.sum():.0%}, heath {cover[..., 1].sum() / cover.sum():.0%}, wet {cover[..., 2].sum() / cover.sum():.0%}; no base status on {(~np.isfinite(f['base_status[class]']) & (share > 0)).any(-1).sum():,} cells, taken as 0.5")
