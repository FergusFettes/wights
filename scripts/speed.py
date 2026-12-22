"""Time a year of 1,000 deer on a 10 km square."""
import time
from wights import Herd
from wights.standin import Square
from wights.start import founders
for size in (100, 250):
    sq = Square(size=size)
    h = Herd(sq.land, sq.standing(0)); founders(h, 1000)
    h.step(sq.food(0, h.standing))
    t = time.perf_counter()
    for _ in range(12): h.step(sq.food(h.month, h.standing))
    print(f"{size} m: {time.perf_counter() - t:.2f} s a year, {h.n} deer at the end")
