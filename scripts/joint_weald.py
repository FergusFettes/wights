"""The joint draws on weald's ground layer, each with and without bracken. part of 4, 15 draws each: out/jweald<part>.npz
uv run --with <weald checkout> python scripts/joint_weald.py <part>"""
import sys
from functools import partial

import numpy as np
from joint import NAMES, build, draws, run

from wights.wealdground import WealdSquare

N = 15


def ground(d, bracken):
    d = dict(zip(NAMES, d))
    times = np.array([d["grassland"] / 3500, d["heath_x"], 1.0, d["wet_x"]])
    return partial(WealdSquare, bracken=bracken, traits={"g": lambda g: g * times, "life": lambda v: np.where(v > 0, d["life"], v)})


if __name__ == "__main__":
    part, D = int(sys.argv[1]), draws(4 * N)
    out = []
    for i in range(part * N, (part + 1) * N):
        s, p = build(D[i])
        out.append([run(s, p, 45, 600, seed=i % 5, ground=ground(D[i], b)) for b in (True, False)])
        print(part, i, flush=True)
    np.savez_compressed(f"out/jweald{part}.npz", draws=D[part * N : (part + 1) * N], names=NAMES, long=out)
