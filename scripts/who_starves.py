"""Which grown hinds starve where deer are few in wild wood (docs/predictions.md 125): their year from November by the food about their home, by fat, by calf and by age.
scripts/arena.sh scripts/who_starves.py PLACE SEED ARM"""

import sys

import numpy as np
from few_split import ARMS, FEW

from wights.arena import arena

place, seed, arm = sys.argv[1], int(sys.argv[2]), sys.argv[3]
much, body = ARMS[arm]
a = arena(place, "high", seed, wood=False, body=body)
h, p = a.herd, a.plants
usual = p.much
p.much = lambda y: much * usual(y)
h.reorder(np.flatnonzero(np.random.default_rng([seed, 5]).random(h.n) < min(1, FEW * a.km2 / h.n)))
rows, was = [], None
dry, size = a.dry.astype(float), h.land.size


def box(v, r=4):
    c = np.pad(np.pad(v, r).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    w = 2 * r + 1
    return c[w:, w:] - c[:-w, w:] - c[w:, :-w] + c[:-w, :-w]


def near(v):
    """Mean over the dry land of a square of 2.25 km, about a hind's range."""
    return box(v * dry) / np.maximum(box(dry), 1e-9)


for y in range(13):
    for m in range(12):
        if m == 10:
            who = h.a["ident"]
            if was is not None:
                rows.append(np.column_stack([was, np.isin(ids, who)]))
            s = h.standing
            local = {k: near(s[..., i]) for i, k in enumerate(("live", "dead", "heather", "wet", "twig"))}
            q = np.flatnonzero((h.a["sex"] == 0) & (h.years >= 2) & (h.years < 9))
            r, c = (h.a["hy"][q] // size).astype(int).clip(0, dry.shape[0] - 1), (h.a["hx"][q] // size).astype(int).clip(0, dry.shape[1] - 1)
            ids = who[q]
            now = np.column_stack([local["live"][r, c] + local["wet"][r, c], local["dead"][r, c], local["heather"][r, c], local["twig"][r, c], 100 * h.fat_share[q], h.kg[q], h.a["calf"][q] >= 0, h.years[q]])
            was = now if y >= 2 else None
        a.month()
x = np.concatenate(rows)
names = ("live grass by home, kg/ha", "dead", "heather", "twig", "fat %", "kg", "calf", "years")
print(f"{place} {seed} {arm}: {len(x)} hind years, {x[:, -1].mean():.3f} live on; over the land live grass {np.percentile((local['live'] + local['wet'])[a.dry], [10, 50, 90]).round()}, by homes {np.percentile(x[:, 0], [10, 50, 90]).round()}")
for i, n in enumerate(names):
    if n == "calf":
        print(f"  {n:26s} with {x[x[:, i] == 1, -1].mean():.3f} (n {int((x[:, i] == 1).sum())}), without {x[x[:, i] == 0, -1].mean():.3f}")
        continue
    cut = np.quantile(x[:, i], np.linspace(0, 1, 6))
    k = np.clip(np.searchsorted(cut, x[:, i], side="right") - 1, 0, 4)
    print(f"  {n:26s} " + "  ".join(f"{x[k == j, i].mean():6.1f}: {x[k == j, -1].mean():.3f}" for j in range(5) if (k == j).any()))
