"""Dry land of Britain at 100 m, from the Ordnance Survey's tidal water (VectorMap District) and Terrain 50, both Open Government Licence. Run with wold's own Python:
WOLD_RAW_PATH=... <wold>/.venv/bin/python scripts/nation_shore.py OUT.npz     tidal water is sea, lochs of the sea and rivers as far as the tide runs; other rivers are not in it. Rows from the north."""

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from wold.cut import ELEVATION
from wold.grid import Grid
from wold.sources import Raw
from wold.sources.ground import _burn, _vmd

NX, NY, SQ = 660_000, 1_230_000, 110_000


def square(at):
    x, y = at
    g = Grid("EPSG:27700", 100.0, x, y, min(x + SQ, NX), min(y + SQ, NY))
    raw = Raw.default(download=False)
    z = ELEVATION["os_terrain50"](raw, g)
    return at, np.isfinite(z) & ~(_burn(_vmd(raw, g, "TidalWater"), g) > 0) if np.isfinite(z).any() else np.zeros(g.shape, bool)


if __name__ == "__main__":
    dry = np.zeros((NY // 100, NX // 100), bool)
    with ProcessPoolExecutor(4) as pool:
        for (x, y), a in pool.map(square, [(x, y) for x in range(0, NX, SQ) for y in range(0, NY, SQ)]):
            r = (NY - y) // 100
            dry[r - a.shape[0] : r, x // 100 : x // 100 + a.shape[1]] = a
    np.savez_compressed(sys.argv[1], dry=np.packbits(dry), shape=dry.shape)
    print(f"dry land {dry.sum() / 100:,.0f} km2")
