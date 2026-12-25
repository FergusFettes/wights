"""Rum's open years for one body and draw: box_go.py BODY DRAW [DIR], to DIR/BODY_DRAW.npz, out by default"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "checks")
from rum import live

body, draw = sys.argv[1], int(sys.argv[2])
to = Path(sys.argv[3] if len(sys.argv) > 3 else "out") / f"{body}_{draw}.npz"
to.parent.mkdir(parents=True, exist_ok=True)
if not to.exists():
    np.savez(to, **live(body, draw))
print(body, draw, "done", flush=True)
