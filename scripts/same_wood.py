"""Ten years of Rannoch's wood with nobody eating: a sum of every state, to hold two wealds against each other. [WEALD=...] scripts/arena.sh scripts/same_wood.py"""

import hashlib
import numpy as np
from wights import browse
from wights.arena import Arena

a = Arena("rannoch", 1)
t = browse.effect(np.full((*a.dry.shape, len(a.wood.taxa)), 0.3))
for _ in range(10):
    a.wood.live(t)
h = hashlib.sha256()
for k in sorted(a.wood.state):
    h.update(k.encode() + np.asarray(a.wood.state[k]).tobytes())
print("STATE", h.hexdigest()[:16], sorted(a.wood.state))
