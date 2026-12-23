"""A rule for how long until a breeding group is over a river, without running deer (docs/predictions.md 41).
Deer come over at COMES x deer on the near bank x chance a look, a year. A spell on the far bank becomes a group if another comes within LIFE years; else it is empty again after LIFE.
uv run python scripts/river_law.py DEER CHANCE..."""

import sys

import numpy as np

COMES, LIFE, GROWS = 12.8, 14.0, 14.0  # a year per deer and unit of chance; years a lone one lives; years from first deer to a group in a spell that works when others are rare


def waits(deer, chance, n=100_000, seed=0):
    rng = np.random.default_rng(seed)
    rate = COMES * deer * chance
    works, t, done = 1 - np.exp(-LIFE * rate), np.zeros(n), np.full(n, np.inf)
    while np.isinf(done).any() and t.min() < 1e5:
        open_ = np.isinf(done)
        t[open_] += rng.exponential(1 / rate, open_.sum())
        won = open_ & (rng.random(n) < works)
        done[won] = t[won] + min(GROWS, 4 + 1 / rate)
        t[open_ & ~won] += LIFE
    return works, done


if __name__ == "__main__":
    for c in sys.argv[2:]:
        works, w = waits(float(sys.argv[1]), float(c))
        print(f"{sys.argv[1]} deer, chance {c}: a first deer leads to a group in {works:.0%}; a group within 50 years {np.mean(w <= 50):.0%}, within 300 {np.mean(w <= 300):.0%}; years, 10 50 90 %: {np.round(np.quantile(w, (0.1, 0.5, 0.9)), 0)}")
