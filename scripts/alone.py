"""Deer too few to compete: weight and fat of each class through the year, against Mitchell et al. 1977 table 9 (live weight = carcase / 0.7)."""
import sys
import numpy as np
from wights import Herd, RED_DEER
from wights.standin import Square
from wights.start import founders

# month index at whose end the table's sample falls: early Jul, late Sep, Oct, Nov, Feb, Mar, Apr
WHEN = (5, 8, 9, 10, 1, 2, 3)
SEEN = {"stag": (77, 92, 82, 78, 68, 65, 66), "yeld": (52, 55, 61, 62, 56, 57, 56), "milk": (50, 51, 50, 49, 47, 46, 49), "calf": (16, 24, 26, 24, 25, 26, 28), "yrl": (0, 0, 37, 0, 0, 0, 0)}

def run(s, n=150, years=9, seed=0, skip=3):
    sq = Square(seed=seed); h = Herd(sq.land, sq.standing(5), month=5, seed=seed, species=s); founders(h, n, seed)
    out = {k: np.full((12, 2), 0.0) for k in SEEN}; hits = {k: np.zeros(12) for k in SEEN}
    rate = np.zeros(4)  # calves born, hinds over 3 at birth time, deaths of 1-8 year olds, their number
    for t in range(years * 12):
        if h.n == 0: break
        r = h.step(sq.food(h.month, h.standing)); m = r.month % 12
        # keep it thin: drop animals at random above n, families whole
        if t < skip * 12: continue
        y, sex, calf = h.years, h.a["sex"], h.a["calf"]
        cls = {"stag": (sex == 1) & (y >= 5) & (y < 11), "calf": y < 1, "yrl": (y >= 1) & (y < 2)}
        ad = (sex == 0) & (y >= 5) & (y < 11); cls["milk"] = ad & (calf >= 0); cls["yeld"] = ad & (calf < 0)
        for k, q in cls.items():
            out[k][m] += h.kg[q].sum(), h.fat_share[q].sum(); hits[k][m] += q.sum()
        d = r.deaths; rate += r.births, ((sex == 0) & (y >= 4)).sum() if m == 5 else 0, ((d[:, 4] > 365) & (d[:, 4] < 8 * 365)).sum(), ((y > 1) & (y < 8)).sum() / 12
    print(f"keep {s.keep_summer} {s.keep_winter}: {h.n} at the end, births per hind over 3 {rate[0] / max(rate[1], 1):.2f}, death a year at 1 to 8 {rate[2] / max(rate[3], 1):.3f}")
    for k in SEEN:
        v = out[k][list(WHEN)] / np.maximum(hits[k][list(WHEN)], 1)[:, None]
        print(f"  {k} model", " ".join(f"{a:4.0f}" for a in v[:, 0]), " fat", " ".join(f"{a:.2f}" for a in v[:, 1]), "\n       seen ", " ".join(f"{a / 0.7:4.0f}" for a in SEEN[k]))

if __name__ == "__main__":
    kv = dict(a.split("=") for a in sys.argv[1:])
    run(RED_DEER._replace(**{k: float(v) for k, v in kv.items()}))
