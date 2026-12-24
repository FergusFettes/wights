"""What the browsing rule costs weald, one thread: whole years with and without, turn about, on a grown wood (docs/predictions.md 92). Weald's python: scripts/drop_time.py"""

import time

import drop
import jax
import numpy as np
from weald.core import model as M

drop.ARMS["none_dense"] = (drop.GL | dict(compact=False), "")  # deer switch off weald's stepping of only the stands that hold trees
ARMS = ("bare_none", "alike", "none", "none_dense", "middle", "bramble")
R = {}
for a in ARMS:
    r, g = drop.build(a)
    rule = M.browse  # build() lays its own over weald's, read when a year is compiled
    g.deer = drop.DEER
    st, _, _ = r.run(range(0, 60), seed=1)
    st, _, _ = r.run(range(60, 70), state=st, seed=1)
    R[a] = [r, st, 70, [], rule]
for k in range(20):
    for a in ARMS if k % 2 else ARMS[::-1]:
        r, st, y, took, M.browse = R[a]
        t = time.process_time()
        st, raw, _ = r.run(range(y, y + 10), state=st, seed=1)
        jax.block_until_ready((st, raw))
        took.append(time.process_time() - t)
        R[a][1:3] = st, y + 10
for a in ARMS:
    q = 1000 * np.array(R[a][3]) / 10
    print(f"{a:12s} ms a year of 400 squares: least {q.min():.2f}, lower quarter {np.quantile(q, 0.25):.2f}, middle {np.median(q):.2f}")
