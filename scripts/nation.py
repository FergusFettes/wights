"""The 1 km deer over all Britain, alone, on open ground (docs/predictions.md 61). scripts/nation.py full|found DRAW [at=608.5,150.5] [years=100] [drift=1] [seed=0] [share=rainfall|tas|one] [leave=none|low|working|high]
full: every cell stocked to nine tenths of its room. found: 18 hinds and 6 stags put down at a place, km east and north, Kent unless told. share: places share a year's luck as they share the rain, or the warmth, of a growing season (scripts/luck_sharing.py), or all alike.
Reads ground.npz, seasons.npz and shore.npz of out/nation, writes out/nation/<mode>_<draw>_<drift>_<share>_<leave>_<seed>.npz"""

import resource
import sys
import time

import numba
import numpy as np

from wights.coarse import FINE, LEAVING, Coarse, Sharing, load


def seasons(name, shape, block=10):
    """The record of growing seasons in blocks of km, sea blocks as the nearest land."""
    z = np.load("out/nation/seasons.npz")
    ny, nx = (n // block for n in shape)
    at = np.clip(z["y"] // block, 0, ny - 1).astype(int) * nx + np.clip(z["x"] // block, 0, nx - 1).astype(int)
    held, a = np.unique(at), z[name]
    mean = np.stack([np.bincount(at, v, ny * nx)[held] for v in a]) / np.bincount(at)[held]
    v, u = np.divmod(np.arange(ny * nx), nx)
    near = np.hypot(np.subtract.outer(v, held // nx), np.subtract.outer(u, held % nx)).argmin(1)
    return mean[:, near].reshape(len(a), ny, nx)


def hinds(c):
    _, sex, age, x, y = c.deer
    k = (sex == 0) & (age >= 2)
    return np.bincount(y[k].astype(int) * c.room.shape[1] + x[k].astype(int), minlength=c.room.size).reshape(c.room.shape)


if __name__ == "__main__":
    mode, i = sys.argv[1], int(sys.argv[2])
    o = dict(a.split("=") for a in sys.argv[3:])
    share, at, leave = o.pop("share", "rainfall"), o.pop("at", "608.5,150.5"), o.pop("leave", "none")
    east, north = map(float, at.split(","))
    here = east, 1230 - north
    o = {k: float(v) for k, v in o.items()}
    years, drift, seed = int(o.get("years", 100)), o.get("drift", 1.0), int(o.get("seed", 0))
    rates = load(f"data/coarse/{i}.npz")
    room = np.load("out/nation/ground.npz")["cover"].astype(float) @ rates.room[:3]
    ny, nx = room.shape
    z = np.load("out/nation/shore.npz")
    dry = np.unpackbits(z["dry"], count=z["shape"].prod()).reshape(z["shape"]).astype(bool)
    rng = np.random.default_rng([seed, 61])
    if mode == "full":
        at = np.repeat(np.arange(room.size), rng.poisson(room.ravel() * 0.9))
        n = len(at)
        sex, age, x, y = rng.integers(0, 2, n), np.minimum(rng.geometric(0.2, n) - 1, 14), at % nx + rng.random(n), at // nx + rng.random(n)
    else:
        n = 24
        sex, age = (np.arange(n) % 4 == 3).astype(int), rng.integers(2, 9, n)
        x, y = here[0] + rng.uniform(-1, 1, n), here[1] + rng.uniform(-1, 1, n)
    ashore = dry[(y * FINE).astype(int), (x * FINE).astype(int)]
    sex, age, x, y = sex[ashore], age[ashore], x[ashore], y[ashore]
    c = Coarse(sex, age, x, y, room, rates, seed=seed, drift=drift, past=room * 0.9 if mode == "full" else None, sharing=None if share == "one" else Sharing(seasons(share, room.shape), room.shape), dry=dry, leaving=LEAVING.get(leave))
    v, u = np.mgrid[:ny, :nx] + 0.5
    away = np.hypot(u - here[0], v - here[1])
    log, maps, spent, swam = [], [], [], np.zeros(4, int)
    for t in range(years + 1):
        h = hinds(c)
        held = h >= 2
        log.append((c.n, held.sum(), away[held].max(initial=0)))
        if t % 10 == 0:
            maps.append(np.bincount(c.deer[4].astype(int) * nx + c.deer[3].astype(int), minlength=room.size).reshape(ny, nx).astype("u2"))
        if t < years:
            t0 = time.time()
            c.step()
            spent.append(time.time() - t0)
            swam += c.swam
    if not dry[(c.deer[4] * FINE).astype(int), (c.deer[3] * FINE).astype(int)].all() or len(np.unique(c.deer[0])) != c.n:
        raise ArithmeticError("a deer in the sea, or two of one name")
    log = np.array(log)
    np.savez_compressed(f"out/nation/{mode}_{i}_{drift:g}_{share}_{leave}_{seed}.npz", log=log, maps=np.array(maps), room=room, spent=spent)
    s = np.median(spent[-20:])
    print(f"{mode} draw {i}, drift {drift:g}, years shared by {share}, leaving {leave}, seed {seed}: {years} years; deer {log[0, 0]:,.0f} to {log[-1, 0]:,.0f}, room {room.sum():,.0f}; cells with 2 hinds {log[-1, 1]:,.0f}, furthest {log[-1, 2]:.0f} km; {swam[0]:,} hinds and {swam[1]:,} stags swam, {swam[2:].sum():,} drowned"
          f"; {sum(spent):.0f} s in steps, {s:.2f} s a year at the end on {numba.get_num_threads()} cores, so {s * 10000 / 3600:.1f} h for 10,000; peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**30:.1f} GB")  # fmt: skip
