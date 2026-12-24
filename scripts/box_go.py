"""Rum's open years for one body and draw: go.py BODY DRAW, to out/BODY_DRAW.npz"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "checks")
from rum import live

body, draw = sys.argv[1], int(sys.argv[2])
to = Path("out") / f"{body}_{draw}.npz"
to.parent.mkdir(exist_ok=True)
if not to.exists():
    np.savez(to, **live(body, draw))
print(body, draw, "done", flush=True)
