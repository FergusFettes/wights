"""Does a copy's life touch the herd it was copied from? The same herd with and without a passed copy run beside it: scripts/passing_apart.py DRAW"""

import copy
import sys
import numpy as np

sys.path.insert(0, "scripts")
from passing import OUT, begin, remember, through, year

i = int(sys.argv[1])
table = np.load(OUT / f"bodies_{i}.npy")
ends = []
for branch in (False, True):
    h, sq, room, past = begin(i, 5000 + 100 * i, 5)
    for y in range(4):
        year(h, sq)
        past = remember(past, h)
        if branch and y == 0:
            before = h.standing.copy()
            g, own = through(h, past, room, table), copy.copy(sq)
            print("shares standing food", np.shares_memory(g.standing, h.standing))
            for _ in range(5):
                year(g, own)
            print("herd's food changed by the copy", np.abs(h.standing - before).max(), "copy", g.n)
    ends.append((h, sq.state))
a, b = ends
print(
    "same deer",
    a[0].n == b[0].n and all(np.array_equal(a[0].a[k], b[0].a[k]) for k in a[0].a),
    "same food",
    np.array_equal(a[0].standing, b[0].standing),
    "same plants",
    all(np.array_equal(np.asarray(a[1][k]), np.asarray(b[1][k])) for k in ("gl_live", "gl_dead")),
    a[0].n,
)
