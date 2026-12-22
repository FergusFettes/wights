"""The joint draws on weald's ground layer, each on two states of the ground. part of 4, 15 draws each: out/<name><part>.npz
jweald: bracken everywhere, none (weald 8e3deaa). jarrive: heather and bracken arriving for 30 and 100 years (947e36f)
uv run --with <weald checkout> python scripts/joint_weald.py <part> jweald|jarrive"""
import sys
from functools import partial

import numpy as np
from joint import NAMES, build, draws, run

from wights.wealdground import WealdSquare

N = 15


STATES = dict(jweald=(dict(bracken=True), dict(bracken=False)), jarrive=(dict(age=30), dict(age=100)))


def ground(d, state):
    d = dict(zip(NAMES, d))
    times = np.array([d["grassland"] / 3500, d["heath_x"], 1.0, d["wet_x"]])
    return partial(WealdSquare, **state, traits={"g": lambda g: g * times, "life": lambda v: np.where(v > 0, d["life"], v)})


if __name__ == "__main__":
    part, name, D = int(sys.argv[1]), sys.argv[2], draws(4 * N)
    out = []
    for i in range(part * N, (part + 1) * N):
        s, p = build(D[i])
        out.append([run(s, p, 45, 600, seed=i % 5, ground=ground(D[i], b)) for b in STATES[name]])
        print(part, i, flush=True)
    np.savez_compressed(f"out/{name}{part}.npz", draws=D[part * N : (part + 1) * N], names=NAMES, long=out)
