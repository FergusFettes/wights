"""How fast a front should go if some young hinds leave home and go far: the usual sum for a wave of leaps (a birth each generation, leaps by any curve), no stag wanting, no crowding, no water. scripts/front_sum.py"""

import numpy as np

GROW, AGE, STAY = 0.16, 6.0, 0.35  # growth a year when few; years between mother and daughter; km a generation that homes shift each way without leaving
NEAR = 8.7  # km, the least that counts as leaving (Loe and others 2009)


def speed(share, beyond, grow=GROW, cut=np.inf, n=200_000):
    """share: of hinds that leave; beyond: mean km past NEAR, falling away evenly; cut: none farther."""
    rng = np.random.default_rng(0)
    d = np.minimum(NEAR + rng.exponential(beyond, n), cut) * np.cos(rng.uniform(0, 2 * np.pi, n))
    s = np.linspace(0.002, 0.95 / beyond, 60)
    m = np.array([(1 - share) * np.exp((STAY * k) ** 2 / 2) + share * np.exp(k * d).mean() for k in s])
    return ((grow * AGE + np.log(m)) / s).min() / AGE


if __name__ == "__main__":
    for share in (0.02, 0.05, 0.10, 0.20, 0.35):
        print(f"{share:.0%} of hinds leave: " + ", ".join(f"mean {NEAR + b:.0f} km {speed(share, b):.1f} km a year" for b in (4, 9, 17, 28)))
    print("none past 60 km, 10 %, mean 26:", round(speed(0.1, 17, cut=60), 1))
