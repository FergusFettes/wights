"""5.3 Five small parties set down on empty ground, nobody joining: the share alive after fifty years in the 1 km form (forty tries on each of five draws) against 34 tries of the fine model."""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
from card5 import DRAWS, last

CHECK = dict(id="5.3", mark="all five inside the fine model's 95 % range", data=[], licence="our own runs", kind="spent", expected="1 of 5", levels=["full"], minutes=1)
FINE = (5, 23, 23, 18, 32)  # of 34, docs/predictions.md 57
TRIES = 40


def run(level, data):
    with ProcessPoolExecutor(3) as pool:
        ours = np.array(list(pool.map(last, *zip(*((k, i, TRIES) for k in range(5) for i in DRAWS))))).reshape(5, 5).mean(1)
    names = ("hind in calf", "hind, calf, yearling", "hind and stag", "three hinds, calf", "the same, stag")
    rng, inside, told = np.random.default_rng(0), 0, []
    for name, k, p in zip(names, FINE, ours):
        lo, hi = np.percentile(rng.beta(k + 0.5, 34 - k + 0.5, 100_000), [2.5, 97.5])
        inside += lo <= p <= hi
        told.append(f"{name} {p:.0%} for {k / 34:.0%}")
    return dict(value=float(inside), unit="of 5 inside", better="higher", passed=inside == 5, n=5 * TRIES, parts=dict(zip(names, ours)), note="; ".join(told))
