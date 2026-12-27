"""Room for deer on the joined run's Britain, century by century: weald's trees on wold's ground, less food under a canopy (docs/predictions.md 63). One way: the trees do not feel the deer.
scripts/nation_wood.py [DRAW=3] [wood=low|working|high]     out/nation/wooded_<draw>_<wood>.npz: bp, room (century, north to south, west to east), deer per km2. Reads WEALD_RUN, weald's run of Britain (weald-wn-full.npz)"""

import os
import sys
from pathlib import Path

import numpy as np

from wights.coarse import load

LIGHT, WET = ("birch", "pine", "hazel", "oak", "ash", "aspen", "juniper"), ("alder", "willow")  # the rest (beech, lime, elm, holly, yew) shade like beech
# t dry matter/ha a year under a closed canopy: what grows on the floor, and browse within reach. Measured under oak over hazel, oak-hornbeam and beech; alder secondhand; the rest set beside its like, and all dark browse, assumed.
FOOD = {"light": ((0.2, 0.5, 0.9), (0.07, 0.2, 0.4)), "dark": ((0.02, 0.25, 0.65), (0.0, 0.05, 0.15)), "wet": ((0.4, 1.0, 1.35), (0.07, 0.2, 0.4))}
WAS = 0.95  # t the stand-in's wood floor gives, on which the fine model's room for `wood` rests


def wooded(room, room_wood, cover, crowns, how):
    """room: of the same ground without trees. A wood feeds no more deer than its ground would open; between, by cover, in a straight line."""
    k = ("low", "working", "high").index(how)
    total = np.maximum(sum(crowns.values()), 1e-9)
    kind = lambda n: "light" if n in LIGHT else "wet" if n in WET else "dark"  # noqa: E731
    under = sum(a / total * sum(f[k] for f in FOOD[kind(n)]) for n, a in crowns.items()) * room_wood / WAS
    return room * (1 - cover) + np.minimum(under, room) * cover


if __name__ == "__main__":
    i, how = next((a for a in sys.argv[1:] if a.isdigit()), "3"), next((a for a in sys.argv[1:] if not a.isdigit()), "working")
    rates = load(f"data/coarse/{i}.npz")
    g = np.load("out/nation/ground.npz")
    bare = g["cover"].astype(float) @ rates.room[:3]
    z = np.load(Path(os.environ["WEALD_RUN"]))
    at, bp = z["cell"], z["years_bp"]
    names = [k[len("layer/crown_") :] for k in z.files if k.startswith("layer/crown_")]
    crown = {n: z[f"layer/crown_{n}"] for n in names}
    cover, flat = z["layer/cover"], bare.ravel()[at]
    out = np.zeros((len(bp), bare.size), np.float32)
    print(f"draw {i}, {how}: treeless ground {bare.sum() / 1e6:.2f} M deer; of it on weald's land {flat.sum() / 1e6:.2f} M")
    for t in range(len(bp)):
        out[t, at] = wooded(flat, rates.room[3], cover[t] / 100, {n: crown[n][t].astype(float) for n in names}, how)
        if t % 5 == 0 or t == len(bp) - 1:
            r = out[t, at]
            shut = cover[t] >= 80
            print(f"  {bp[t]} BP: cover {cover[t].mean():.0f} %, room {r.sum() / 1e6:.2f} M, {r.sum() / flat.sum():.2f} of treeless; middle km2 {np.median(r):.1f}, where cover is 80 % or more ({shut.mean():.0%} of land) {r[shut].mean() if shut.any() else 0:.1f} deer per km2")
    np.savez_compressed(f"out/nation/wooded_{i}_{how}.npz", bp=bp, room=out.reshape(len(bp), *bare.shape))
