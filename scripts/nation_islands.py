"""When deer first reach an island from the land across the water: 24 deer put down on the near shore, over many seeds. scripts/nation_islands.py DRAW NAME... [tries=10] [years=400]
Prints for each the years of the first deer, the first hind and the first breeding group (10 hinds of two years and more there, and a calf), and the share of tries that never got one."""

import sys

import numpy as np
from nation import seasons
from scipy.ndimage import label

from wights.coarse import FINE, Coarse, Sharing, load

# name: a place on the near shore, a place on the island; km east and north
PLACES = {"Skye": ((181, 822), (150, 830)), "Mull": ((168, 748), (155, 735)), "Arran": ((180, 640), (195, 640)), "Wight": ((440, 100), (448, 86)), "Anglesey": ((256, 370), (243, 380))}

if __name__ == "__main__":
    o = {k: int(v) for k, v in (a.split("=") for a in sys.argv[2:] if "=" in a)}
    i, tries, years = int(sys.argv[1]), o.get("tries", 10), o.get("years", 400)
    rates = load(f"data/coarse/{i}.npz")
    room = np.load("out/nation/ground.npz")["cover"].astype(float) @ rates.room[:3]
    z = np.load("out/nation/shore.npz")
    dry = np.unpackbits(z["dry"], count=z["shape"].prod()).reshape(z["shape"]).astype(bool)
    land, _ = label(dry, np.ones((3, 3)))
    rain = seasons("rainfall", room.shape)
    for name in (a for a in sys.argv[2:] if "=" not in a):
        (e, n), (ie, in_) = PLACES[name]
        x0, y0, x1, y1 = (int(v) // 10 * 10 for v in (min(e, ie) - 60, 1230 - max(n, in_) - 60, max(e, ie) + 60, 1230 - min(n, in_) + 60))
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, 660), min(y1, 1230)  # a window: the rest of the land is not wanted
        isle = land[int((1230 - in_) * FINE), int(ie * FINE)]
        if isle == 0 or isle == land[int((1230 - n) * FINE), int(e * FINE)]:
            raise ValueError(f"{name}: the two places lie on one land, or in the sea")
        part, shore, there = room[y0:y1, x0:x1], dry[y0 * FINE : y1 * FINE, x0 * FINE : x1 * FINE], land[y0 * FINE : y1 * FINE, x0 * FINE : x1 * FINE] == isle
        share = Sharing(rain[:, y0 // 10 : y1 // 10, x0 // 10 : x1 // 10], part.shape)
        got = np.full((tries, 3), np.inf)
        for t in range(tries):
            rng = np.random.default_rng([t, 62])
            x, y = e - x0 + rng.uniform(-1, 1, 200), 1230 - n - y0 + rng.uniform(-1, 1, 200)
            ok = np.flatnonzero(shore[(y * FINE).astype(int), (x * FINE).astype(int)])[:24]
            c = Coarse((np.arange(24) % 4 == 3).astype(int), rng.integers(2, 9, 24), x[ok], y[ok], part, rates, seed=1000 + t, sharing=share, dry=shore)
            for k in range(1, years + 1):
                c.step()
                on = there[(c.deer[4] * FINE).astype(int), (c.deer[3] * FINE).astype(int)]
                for j, hit in enumerate((on.any(), (on & (c.deer[1] == 0)).any(), (on & (c.deer[1] == 0) & (c.deer[2] >= 2)).sum() >= 10 and (on & (c.deer[2] == 0)).any())):
                    if hit:
                        got[t, j] = min(got[t, j], k)
                if np.isfinite(got[t]).all():
                    break
        tell = lambda a: f"{np.isinf(a).sum()} of {tries} never" + (f", else {np.sort(a[np.isfinite(a)]).astype(int).tolist()}" if np.isfinite(a).any() else "")
        print(f"draw {i} {name}: first deer {tell(got[:, 0])}; first hind {tell(got[:, 1])}; breeding group {tell(got[:, 2])}", flush=True)
