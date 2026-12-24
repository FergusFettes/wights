"""A long run of the deer (scripts/nation_long.py) as a history palimpsest can play. Run with palimpsest's own Python:
<palimpsest>/.venv/bin/python scripts/nation_page.py out/nation/long_<NAME>.npz OUT.npz"""

import json
import sys

import numpy as np
from palimpsest.history import History, Writer

FAULTS = (
    "Deer alone on bare ground: no trees, wolves, people or other grazers, so far too many deer for any real Britain, most of all on lowland grass. Today's coast, ground and climate are held still "
    "and the 24 deer in Kent are put there by hand, so no date here is a date of history. Their front runs some 13 % slower than in the detailed deer model it stands for, and how fast that one spreads rests on an assumed number. "
    "Stags take to the water too readily. Rivers above the tide do not hold deer back. The first km from the sea holds too few."
)

if __name__ == "__main__":
    z = np.load(sys.argv[1])
    frames, rows, about = z["frames"], json.loads(str(z["rows"])), json.loads(str(z["about"]))
    land = np.broadcast_to(z["land"] > 0, frames.shape)
    start = 10_000
    with Writer(sys.argv[2], years_bp=start - 100 * np.arange(len(frames)), land=land, west=0, north=1_230_000, cell_m=1000, title="Red deer on open ground, from 24 in Kent",
                credit="wights, 1 km deer; ground from wold; shore from the Ordnance Survey and years from the Met Office, Open Government Licence", faults=FAULTS) as w:  # fmt: skip
        w.layer(np.minimum(frames, 255).astype("u1"), key="deer", label="Red deer", group="Animals", lo=0, step=1, unit="per km2", max=60, ramp="green", text="Deer of all ages with their home in the square, in November.")
        w.events(rows)
    h = History(sys.argv[2])
    if not (h.layer("deer").sum() == np.minimum(frames, 255)[land].sum() and len(h.events) == len(rows)):
        raise ArithmeticError("what is read back is not what was written")
    print(f"{len(h.years)} frames, {len(h.cell):,} cells, {len(h.events):,} rows, longest text {max(len(r['text']) for r in rows)}; draw {about['draw']}, drift {about['drift']:g}, seed {about['seed']}")
