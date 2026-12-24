"""Do years that differ by place change the number of deer, or only how they swing? The stocked nation over several seeds. scripts/nation_years.py DRAW SHARE SEED... [years=100]"""

import sys

import numpy as np
from nation import seasons

from wights.coarse import Coarse, Sharing, load

if __name__ == "__main__":
    i, share, seeds = int(sys.argv[1]), sys.argv[2], [int(a) for a in sys.argv[3:]]
    rates = load(f"data/coarse/{i}.npz")
    room = np.load("out/nation/ground.npz")["cover"].astype(float) @ rates.room[:3]
    ny, nx = room.shape
    sharing = None if share == "one" else Sharing(seasons(share, room.shape), room.shape)
    for seed in seeds:
        rng = np.random.default_rng([seed, 61])
        at = np.repeat(np.arange(room.size), rng.poisson(room.ravel() * 0.9))
        n = len(at)
        c = Coarse(rng.integers(0, 2, n), np.minimum(rng.geometric(0.2, n) - 1, 14), at % nx + rng.random(n), at // nx + rng.random(n), room, rates, seed=seed, past=room * 0.9, sharing=sharing)
        heads = []
        for _ in range(100):
            c.step()
            heads.append(c.n)
        a = np.array(heads[20:]) / room.sum()
        print(f"{i} {share} seed {seed}: deer over room {a.mean():.3f}, sd of log {np.log(a).std():.3f}, least {a.min():.2f}, most {a.max():.2f}", flush=True)
