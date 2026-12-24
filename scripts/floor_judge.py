"""The marks of docs/predictions.md 86: uv run python scripts/floor_judge.py, after floor.py humber"""

import sys

import numpy as np
from floor_fit import load

RULE = dict(m=7.35, a=0.173, c=12.2)
Q = {"low": 0.243, "middle": 0.407, "high": 0.729}


def rule(z, q):
    F = z["floor"] * z["crowns"] / 1000
    return z["offer"] * -np.expm1(-q * (1 + RULE["m"] * F) * z["deer"] * (z["grass"] + RULE["a"]) / (z["round"] + RULE["a"]) / (z["offer"] + RULE["c"]))


if __name__ == "__main__":
    z = load(sys.argv[1] if sys.argv[1:] else "humber_*.npz")
    part = lambda a, x: (x * z["land"])[a].sum() / (z["offer"] * z["land"])[a].sum()  # noqa: E731
    told = {n: rule(z, q) for n, q in Q.items()}
    B = np.unique(z["body"])
    keep = {}
    for d, v, mixes in ((5, 250, (0.6, 2.0)), (5, 800, (0.6, 2.0)), (2, 400, (0.6,)), (10, 400, (0.6,))):
        at = (z["deer"] == d) & (z["level"] == v) & (z["seed"] == 7)
        fine = np.array([part(at & (z["body"] == b) & (z["mix"] == m), z["eaten"]) for m in mixes for b in B])
        one = at & (z["body"] == B[0]) & (z["mix"] == 0.6)
        r = {n: part(one, x) for n, x in told.items()}
        keep[d, v] = fine, r
        print(f"{d} deer, floor {v}: fine middle {np.median(fine):.3f}, {fine.min():.3f} to {fine.max():.3f}, sd log {np.log(fine).std(ddof=1):.2f}; rule {r['low']:.3f}, {r['middle']:.3f}, {r['high']:.3f}; middle over fine {r['middle'] / np.median(fine):.2f}; held {((fine >= r['low']) & (fine <= r['high'])).sum()} of {len(fine)}")
        for m in mixes:
            print(f"   mix {m}: " + ", ".join(f"{int(b)} {x:.3f}" for b, x in zip(B, fine[mixes.index(m) * len(B) :])))
    a, b = keep[5, 800], keep[5, 250]
    print(f"800 over 250: fine {np.median(a[0] / b[0]):.2f} ({(a[0] / b[0]).min():.2f} to {(a[0] / b[0]).max():.2f}), rule {a[1]['middle'] / b[1]['middle']:.2f}")
    seen = lambda b, s: (lambda at: np.log(np.maximum(z["eaten"][at] / z["offer"][at], 1e-3)))((z["body"] == b) & (z["seed"] == s) & (z["deer"] == 5) & (z["level"] == 250) & (z["mix"] == 0.6) & (z["offer"] > 0.05))  # noqa: E731
    at = (z["body"] == B[0]) & (z["seed"] == 7) & (z["deer"] == 5) & (z["level"] == 250) & (z["mix"] == 0.6) & (z["offer"] > 0.05)
    mid = np.log(np.maximum(told["middle"][at] / z["offer"][at], 1e-3))
    rms = lambda x: np.sqrt((x**2).mean())  # noqa: E731
    print(f"by km2, rms log: rule {np.mean([rms(mid - seen(b, 7)) for b in B]):.2f}, twins {np.mean([rms(seen(b, 7) - seen(b, 8)) for b in B]):.2f}")
