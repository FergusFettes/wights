"""Rock, drift, lochs, rain and winter cold above each gauge of build and test, no flow read. Writes data/basins_scotland.csv.

WOLD_RAW_PATH=... uv run --with-editable $WOLD_AT python scripts/base_flow_basins.py     needs out/basins/basins.npz from wold's experiments/gauge_basins.py"""

import csv

import numpy as np
import pyogrio
from wold import rivers
from wold.cut import climate_fields, plan_sources
from wold.grid import Grid
from wold.sources import Raw

if __name__ == "__main__":
    raw, cells = Raw.default(download=False), Grid("EPSG:27700", 1000.0, *rivers.BRITAIN)
    z = np.load("out/basins/basins.npz", allow_pickle=True)
    km2, pr, tas = z["km2"], z["pr"], z["tas"]
    clim, _ = climate_fields(raw, cells, plan_sources(cells, None, {"climate": ["hadukgrid"]})[1])
    # The basins file does not say where its cells are: find them by their climate. The few that share one (a coast with no data) take the next in order.
    key = lambda p, t: [r.tobytes() for r in np.c_[p, t].astype("float32")]  # noqa: E731
    place = {}
    for i, k in enumerate(key(clim["pr"].reshape(-1, 12), clim["tas"].reshape(-1, 12))):
        place.setdefault(k, []).append(i)
    here = [place[k] for k in key(pr, tas)]
    sure = np.array([len(p) == 1 for p in here])
    at, last = np.zeros(len(here), np.int64), -1
    for j, p in enumerate(here):
        at[j] = last = next(i for i in p if i > last)
    assert (np.diff(at) > 0).all() and sure.mean() > 0.95, "cells out of order"
    print(f"{(~sure).sum()} of {len(sure)} cells share a climate")
    path = raw.get("hydrolakes", "hydrolakes/HydroLAKES_polys_v10_shp.zip")
    lakes = pyogrio.read_dataframe(f"/vsizip/{path}/HydroLAKES_polys_v10_shp/HydroLAKES_polys_v10.shp", columns=["Lake_area"], bbox=(-8.7, 49.8, 2.0, 61.0)).to_crs(27700)
    c = lakes.geometry.representative_point()
    x0, _, _, y1 = rivers.BRITAIN
    col, row = ((c.x - x0) // 1000).astype(int).to_numpy(), ((y1 - c.y) // 1000).astype(int).to_numpy()
    ok = (col >= 0) & (row >= 0) & (col < cells.shape[1]) & (row < cells.shape[0])
    loch = np.bincount(row[ok] * cells.shape[1] + col[ok], weights=lakes.Lake_area.to_numpy()[ok], minlength=cells.shape[0] * cells.shape[1])[at]
    area = km2.sum(1)
    part = lambda k, classes: (km2 @ np.isin(z[k], classes).astype("float32")) / area  # noqa: E731
    mean = lambda v: np.array([np.nansum(w * v) / w[np.isfinite(v)].sum() for w in km2])  # noqa: E731
    cols = {
        "rain": mean(pr.sum(1)), "peat": part("superficial_class", (6,)), "gravel": part("superficial_class", (2, 4, 5)), "bare": part("superficial_class", (0,)),
        "igneous": part("bedrock_class", (9, 10)), "sandstone": part("bedrock_class", (3, 6)), "winter": mean(tas[:, [11, 0, 1]].mean(1)),
        "loch": np.array([(loch * (w > 0.5)).sum() for w in km2]) / area,
    }  # fmt: skip
    ids = [str(int(float(i))) for i in z["id"]]
    parts = {r["id"]: r["part"] for r in csv.DictReader(open("../wold/checks/data/river_gauges.csv"))}
    with open("data/basins_scotland.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("id", "part", "km2", *cols))
        for i, g in enumerate(ids):
            if area[i] >= 50 and (int(g) < 22000 or 77000 <= int(g) < 98000 or int(g) > 104000):  # Scotland's gauges
                w.writerow((g, parts[g], f"{area[i]:.1f}", *(f"{v[i]:.4f}" for v in cols.values())))
