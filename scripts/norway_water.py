"""Water and bridges of Norway where the deer were, from Kartverket's N250 map (CC BY 4.0), as a grid of 25 m in UTM 32.

uv run --with pyogrio --with geopandas --with rasterio python scripts/norway_water.py     writes out/norway/water.npz"""

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
from rasterio.features import rasterize
from rasterio.transform import from_origin

GDB = f"/vsizip/{Path('data/raw/n250/n250_fgdb.zip').resolve()}/Basisdata_0000_Norge_25833_N250Kartdata_FGDB.gdb"
RES, WEST, NORTH, EAST, SOUTH = 25, 270_000, 7_115_000, 650_000, 6_580_000
SHAPE = (NORTH - SOUTH) // RES, (EAST - WEST) // RES
KINDS = {"Havflate": 1, "Innsjø": 2, "InnsjøRegulert": 2, "Elv": 3}


def burn(shapes):
    # Every pixel touched, so that a thin river has no gaps to slip through at the corners.
    return rasterize(shapes, SHAPE, transform=from_origin(WEST, NORTH, RES, RES), all_touched=True, dtype="uint8")


if __name__ == "__main__":
    names = ",".join(f"'{k}'" for k in KINDS)
    w = pyogrio.read_dataframe(GDB, layer="N250_Arealdekke_omrade", columns=["objtype"], where=f"objtype in ({names})").to_crs(25832)
    w["k"] = w.objtype.map(KINDS)
    water = burn(zip(w.sort_values("k", ascending=False).geometry, w.sort_values("k", ascending=False).k, strict=True))
    s = pyogrio.read_dataframe(GDB, layer="N250_Arealdekke_senterlinje", columns=["objtype", "vannbredde"], where="objtype = 'ElvBekk'").to_crs(25832)
    s = s.sort_values("vannbredde")
    lines = burn(zip(s.geometry, s.vannbredde.astype(int), strict=True))
    r = pyogrio.read_dataframe(GDB, layer="N250_Samferdsel_senterlinje", columns=["objtype", "medium"], where="medium = 'L'").to_crs(25832)
    b = pd.concat([g.get_coordinates() for g in [gpd.GeoSeries(r.geometry.segmentize(50).values)]])
    Path("out/norway").mkdir(parents=True, exist_ok=True)
    np.savez_compressed("out/norway/water.npz", water=water, lines=lines, bridges=b.to_numpy())
    print("share water", (water > 0).mean().round(3), "kinds", np.bincount(water.ravel()), "lines", np.bincount(lines.ravel()), "bridges", len(r))
