"""The three diet tests of docs/evidence.md, which nothing was fitted to."""
import numpy as np

from wights import RED_DEER, Food, Herd, Land
from wights.standin import DIGEST, Square, Supply
from wights.start import founders

SEEN = {250: 0.60, 500: 0.30, 800: 0.10, 1000: 0.04}


def mosaic(grass, month=8, n=10):
    """A quarter grass in one block, the rest heather, food put back each month."""
    stock = np.zeros((n, n, 2))
    stock[: n // 2, : n // 2, 0] = grass
    stock[..., 1] = np.where(stock[..., 0] > 0, 0, 1300)
    land = Land(100.0, np.zeros((n, n)), np.ones((n, n), bool))
    h = Herd(land, stock, 0, month)
    h.add([0] * 30, 6 * 365, 80, 0.1, np.linspace(200, 800, 30), np.linspace(200, 800, 30))
    f = Food(("grass", "heather"), np.zeros((n, n, 2)), np.zeros(2), np.array([-1, -1]), DIGEST[[0, 2], month], np.array([1.0, 0.75]), 12.0)
    eaten = h.step(f).eaten.sum((0, 1))
    return eaten[1] / eaten.sum()


def seasons(cover, years=4, n=1500):
    sq = Square(supply=Supply(cover=cover))
    h = Herd(sq.land, sq.standing(5), 0, 5)
    founders(h, n)
    ate, days = np.zeros((12, 4)), np.zeros((12, 4))
    for t in range(12 * years):
        o = h.step(sq.food(h.month, h.standing))
        if t >= 7:
            ate[o.month % 12] += o.eaten.sum((0, 1))
            days[o.month % 12] += (o.presence[..., None] * sq.cover).sum((0, 1))
    w, s = [11, 0, 1, 2], [5, 6, 7]
    share = lambda x, m: x[m].sum(0) / x[m].sum()
    return share(ate, w), share(ate, s), share(days, w), share(days, s), h.n


if __name__ == "__main__":
    got = {g: mosaic(g) for g in SEEN}
    for g, v in got.items():
        print(f"1. grass {g:5d} kg/ha: heather {v:.2f}, seen {SEEN[g]:.2f}  {'ok' if abs(v - SEEN[g]) <= 0.15 else 'MISS'}")
    np.set_printoptions(precision=2, suppress=True)
    a = seasons((0.05, 0.65, 0.20, 0.10), n=800)
    print("2. heather hill, 5% grassland. Diet green, dead, heather, browse: winter", a[0], "summer", a[1], "ok" if a[0][2] > 0.5 and a[0][2] > a[1][2] else "MISS", "herd", a[4])
    b = seasons((0.15, 0.45, 0.30, 0.10))
    print("3. square. Deer-days on grassland: winter %.2f, summer %.2f" % (b[2][0], b[3][0]), "ok" if all(0.5 <= x[0] <= 0.9 for x in (b[2], b[3])) else "MISS", "diet winter", b[0], "summer", b[1], "herd", b[4])
