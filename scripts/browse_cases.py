"""Cases with answers for a copy of wights.browse kept elsewhere: uv run python scripts/browse_cases.py -> tests/browse_cases.npz. Every input and output by name; an answer is told by what made it, taken_low say."""

import numpy as np

from wights import browse

TREES = tuple(browse.SCOTTISH)


def answers(z):
    out = {"offer": browse.offer(z["stems"], z["dbh"], z["height"], z["seedlings"])}
    on = out["offer"]
    for k, rule in browse.HELD.items():
        eaten = out[f"taken_{k}"] = browse.taken(z["deer"], on.sum(-1), z["crowns"], z["grass"], z["grass_round"], rule)
        for name, table in (("scottish", browse.SCOTTISH), ("hainich", browse.HAINICH)):
            bitten = browse.split(eaten, on, [table[t] for t in TREES])
            out |= {f"{what}_{k}_{name}": v for what, v in browse.effect(bitten).items()}
    return out


def cases(n=60, sizes=6):
    rng = np.random.default_rng(85)
    z = dict(stems=10 ** rng.uniform(-1, 3.5, (n, len(TREES), sizes)), dbh=rng.uniform(0.5, 30, (n, len(TREES), sizes)), seedlings=10 ** rng.uniform(0, 3.7, (n, len(TREES))),
             deer=rng.choice([0, 1, 2, 5, 10], n).astype(float), crowns=rng.uniform(0, 1, n), grass=rng.uniform(0, 1, n), grass_round=rng.uniform(0.05, 0.8, n))  # fmt: skip
    z["height"] = 1.3 + 0.8 * z["dbh"]
    z["stems"][:3], z["seedlings"][:3] = 0, 0  # bare ground
    z["stems"][3:6, 2:], z["seedlings"][3:6, 2:] = 0, 0  # two trees only
    z["grass"] *= 1 - z["crowns"]
    return z


if __name__ == "__main__":
    z = cases()
    np.savez_compressed("tests/browse_cases.npz", trees=np.array(TREES), **{f"in_{k}": v for k, v in z.items()}, **{f"out_{k}": v for k, v in answers(z).items()})
