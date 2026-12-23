"""Every place where a road or railway of N250 runs over mapped water: its marked bridges are few. Tunnels are left out.

uv run --with pyogrio --with geopandas python scripts/norway_roads.py     writes out/norway/road_crossings.npy, x and y in UTM 32"""

import geopandas as gpd
import numpy as np
import pyogrio
import shapely
from norway_water import GDB, KINDS

if __name__ == "__main__":
    names = ",".join(f"'{k}'" for k in KINDS)
    w = pyogrio.read_dataframe(GDB, layer="N250_Arealdekke_omrade", columns=["objtype"], where=f"objtype in ({names})").to_crs(25832)
    r = pyogrio.read_dataframe(GDB, layer="N250_Samferdsel_senterlinje", columns=["objtype", "medium"], where="medium in ('T', 'L') and objtype in ('Veglenke', 'Bane')").to_crs(25832)
    road, water = gpd.GeoSeries(r.geometry.values), w.geometry.values
    i, j = shapely.STRtree(water).query(road.values, predicate="intersects")
    over = shapely.intersection(road.values[i], np.asarray(water)[j])
    over = over[shapely.length(over) > 15]  # shorter ones are roads that brush a shore
    points = shapely.get_coordinates(shapely.segmentize(over, 50))
    np.save("out/norway/road_crossings.npy", points)
    print(len(over), "places where a road runs over water;", len(points), "points")
