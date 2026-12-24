"""Mark 2 of predictions 60: do small groups last fifty years in the 1 km form as often as in the fine model (57)? Same parties, 25 km2, nobody joining, no leaving. scripts/coarse_fifty.py [tries=40] [mate=2] [thin=1]"""

import sys

import numpy as np
from first_fifty import PARTIES
from joint import build, draws

from wights.coarse import Coarse, load
from wights.standin import Square

FINE = {"hind in calf": 5, "she with calf and yearling": 23, "hind in calf and stag": 23, "three hinds and a calf": 18, "the same and a stag": 32}  # of 34
DRAWS = (0, 3, 8, 22, 39)


def lasts(party, room, rates, seed, mate, thin=1.0):
    rng = np.random.default_rng([seed, 57])
    sex = np.array([rng.integers(2) if s is None else s for s, _ in party])
    age = np.array([int(a) if a else rng.integers(2, 10) for _, a in party])
    # A stag whose name is -1 stands by until the calves the hinds carry are born, and is then taken away.
    who, k = np.append(np.arange(len(sex)), -1), len(sex)
    c = Coarse(np.append(sex, 1), np.append(age, 5), np.full(k + 1, 2.5), np.full(k + 1, 2.5), room, rates, seed=seed, mate=mate, who=who, thin=thin)
    c.step()
    c.deer = tuple(a[c.deer[0] != -1] for a in c.deer)
    for _ in range(49):
        if c.n == 0:
            return False
        c.step()
    return c.n > 0


if __name__ == "__main__":
    o = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])}
    tries, mate = int(o.get("tries", 40)), int(o.get("mate", 2))
    grounds = []
    for i in DRAWS:
        rates = load(f"data/coarse/{i}.npz")
        cover = Square(5000.0, 100.0, i, build(draws()[i])[1]).cover.reshape(5, 10, 5, 10, -1).mean((1, 3))
        grounds.append((cover @ rates.room, rates))
    worse = 0.0
    for name, party in PARTIES.items():
        by = [np.mean([lasts(party, *g, 1000 * i + t, mate, o.get("thin", 1.0)) for t in range(tries)]) for i, g in zip(DRAWS, grounds)]
        p, k = np.mean(by), FINE[name]
        lo, hi = np.percentile(np.random.default_rng(0).beta(k + 0.5, 34 - k + 0.5, 100_000), [2.5, 97.5])
        worse += (k / 34 - p) ** 2 / (p * (1 - p) * (1 / 34 + 1 / (tries * len(DRAWS))))
        print(f"{name:28s} fine {k / 34:.0%} ({lo:.0%} to {hi:.0%}) | 1 km {p:.0%}, by draw {np.round(by, 2)}{'' if lo <= p <= hi else '   OUTSIDE'}")
    print(f"all five together: chi squared {worse:.1f}; over 11.1 is no match at 0.05")
