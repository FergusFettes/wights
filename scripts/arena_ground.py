"""Grow and file the ground and wood of a standing place (src/wights/arena.py). Run with palimpsest's own Python, which knows ground, weather and wood; it changes nothing there:
$PALIMPSEST_AT/.venv/bin/python scripts/arena_ground.py lakes|humber|breckland|rannoch|arran|breckwide|e250n740 SEED [YEARS] [CELL]"""

import dataclasses
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from palimpsest import starts
from palimpsest.build import build
from palimpsest.models.deer import WADE
from palimpsest.models.ground import TREE_FIELDS
from scipy import ndimage

BOXES = {"lakes": (327_000, 507_000), "humber": (480_000, 418_000), "breckland": (582_000, 278_000), "rannoch": (253_270, 749_202)}  # as palimpsest's tools/shock.py
WIDE = {"arran": (185_000, 619_000, 207_000, 653_000), "breckwide": (572_000, 268_000, 602_000, 298_000)}  # the whole island, wold's box; 30 km about Breckland's
HOME = Path(os.environ.get("WIGHTS_CACHE", "~/.cache/wights")).expanduser() / "arena"


def main(place, seed, years=600, cell=250):
    t0, seed, years, cell = time.time(), int(seed), int(years), int(cell)
    if place in WIDE:
        box = list(WIDE[place])
    else:
        corner = (int(place[1:4]) * 1000, int(place[5:]) * 1000) if place[0] == "e" and place[4:5] == "n" else BOXES[place]  # e250n740: 10 km from that corner in km
        x, y = (round(v / cell) * cell for v in corner)
        box = [x, y, x + 10_000, y + 10_000]
    w = build(dict(world="place", box=box, size=cell, precision="float32", seed=seed, deer=-1, crowns="crowded"))
    trees, water = (next(p for p in w.parts if p.name == n) for n in ("trees", "water"))
    try:
        starts.begin(w, f"{place}-{cell}-s{seed}")
        wood = "palimpsest's kept start"
    except ValueError:
        w.advance(12 * years)
        wood = f"grown {years} years here"
    now = {k: np.asarray(w.board.now(k)) for k in TREE_FIELDS}
    usual = {k[6:]: np.asarray(w.board.now(k)) for k in w.board.past if k.startswith("usual_")}  # the mean of about the last ten years, under these trees
    share, land = now["site_fraction"], w.grid.land
    wet = share[..., [c.treeless for c in trees.classes]].sum(-1)
    dry = land & (wet < WADE)
    width = np.where(dry, 0.0, np.maximum(2 * ndimage.distance_transform_edt(~dry) - 1, 1) * cell)
    v = w.settings["versions"]
    cfg = trees.runner.model.cfg
    head = dict(place=place, seed=seed, cell=cell, box=box, wood=wood, versions={k: v[k] for k in ("weald", "wold", "palimpsest", "ground_store")},
                rules={f.name: str(getattr(cfg, f.name)) for f in dataclasses.fields(cfg)}, classes=[dataclasses.asdict(c) for c in trees.classes], taxa=trees.taxa)
    HOME.mkdir(parents=True, exist_ok=True)
    out, part = HOME / f"{place}-{seed}-ground.npz", HOME / f".{place}-{seed}.part.npz"
    np.savez_compressed(part, head=json.dumps(head), land=land, dry=dry, width=width, seed_in=trees.arriving, **{f"now/{k}": a.astype("f4") for k, a in (now | usual).items()},
                        **{f"trees/{k}": np.asarray(a) for k, a in trees.trees.items()})
    part.rename(out)
    print(out, wood, f"{trees.seen['ba'][land].sum(-1).mean():.1f} m2/ha, cover {trees.seen['cover'][land].mean():.2f}, walkable {dry.mean():.2f}, {out.stat().st_size / 1e6:.1f} MB, {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
