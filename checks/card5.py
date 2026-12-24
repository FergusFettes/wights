"""The 1 km form beside the fine model: what card 5 scores. Fine runs are kept in out/spread and out/fifty (scripts/spread.py, scripts/first_fifty.py); the 1 km form is run anew by today's code, draws side by side."""

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

for k in ("NUMBA_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "OPENBLAS_NUM_THREADS"):  # the draws run side by side instead
    os.environ.setdefault(k, "1")
ROOT = Path(__file__).parents[1]
sys.path[:0] = [str(ROOT / "scripts")]
DRAWS = (0, 3, 8, 22, 39)
TWINS = ("third", "twin")  # the same grounds and first deer, other weather and luck: predictions.md 60, the third test


def one(i, tries=4):
    import numba

    numba.set_num_threads(1)
    from coarse_check import start
    from coarse_rates import SIDE, ground

    from wights.coarse import Coarse, load

    def told(n):
        late = np.maximum(n[len(n) // 2 :], 1)
        return np.mean(late) / SIDE**2, np.diff(np.log(late)).std()

    fine, form = [], []
    for name in TWINS:
        r = np.load(ROOT / f"out/spread/{name}_{i}.npz")["rows"]
        fine.append(told(np.bincount(r[:, 0].astype(int))))
    first, rates, years = r[r[:, 0] == 0], load(ROOT / f"data/coarse/{i}.npz"), int(r[:, 0].max())
    room = ground(i, 4000) @ rates.room
    for t in range(tries):
        c, n = Coarse(*start(first), room, rates, seed=100 + t), []
        for _ in range(years + 1):
            n.append(c.n)
            c.step()
        form.append(told(np.array(n)))
    return np.log(fine), np.log(np.median(form, 0))


def beside(k):
    """rms of the log for number k (0 deer, 1 swing): the 1 km form from a fine run; one twin from the other; the form over the fine as a whole."""
    with ProcessPoolExecutor(2) as pool:
        out = list(pool.map(one, DRAWS))
    fine, form = np.array([a[:, k] for a, _ in out]), np.array([b[k] for _, b in out])[:, None]
    rms = lambda v: float(np.sqrt((v**2).mean()))  # noqa: E731
    return rms(form - fine), rms(fine[:, 0] - fine[:, 1]), float(np.exp((form - fine).mean()) - 1)


def last(k, i, tries, mate=2):
    """Of `tries` herds on draw i, the share of party k alive after fifty years."""
    import numba
    from coarse_fifty import lasts
    from first_fifty import PARTIES
    from joint import build, draws

    from wights.coarse import load
    from wights.standin import Square

    numba.set_num_threads(1)
    rates = load(ROOT / f"data/coarse/{i}.npz")
    cover = Square(5000.0, 100.0, i, build(draws()[i])[1]).cover.reshape(5, 10, 5, 10, -1).mean((1, 3))
    return sum(lasts(list(PARTIES.values())[k], cover @ rates.room, rates, 1000 * i + t, mate) for t in range(tries)) / tries
