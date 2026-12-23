"""How long until a breeding group is over a river, without running deer (docs/predictions.md 44). Second form; the first failed (41).

A try begins COMES x deer on the near bank x chance a look, a year. It works with chance alone + (1 - alone)(1 - exp(-life x tries a year)): by itself, or because others join in time.
A try that fails keeps the bank LASTS years; one that works takes GROWS years.
uv run python scripts/river_law.py fit                         alone and life, by pasture, from the herds of sections 40 to 43
uv run python scripts/river_law.py PASTURE DEER CHANCE..."""

import sys

import numpy as np

COMES, LASTS, GROWS = 15.0, 14.0, 9.0
CHANCES = ("0.0001", "0.00003", "0.00001", "0.000003", "0.000001")
RULE = {"steady": (0.165, 9.0), "d6": (0.120, 5.8)}  # alone, life in years; fitted once, on 23 December 2026


def works(rate, alone, life):
    return alone + (1 - alone) * (1 - np.exp(-life * rate))


def seen(place):
    """Tries a year, tries, tries that worked: one row for each case run."""
    from pathlib import Path

    from river_group import spells

    out = []
    for c in CHANCES:
        for party in ("", "+1", "+2"):
            z = [np.load(p) for p in Path("out/group").glob(f"{place}{party}_{c}_*.npz")]
            if z:
                near = np.mean([q["over"][:, 0].mean() for q in z])
                out.append((COMES * near * float(c), sum(len(spells(q["over"])) for q in z), sum(np.isfinite(q["group"]) for q in z), c + party))
    return out


def fit(place):
    rows = seen(place)
    a, b = np.meshgrid(np.linspace(0.005, 0.6, 120), np.linspace(0, 30, 121), indexing="ij")
    ll = sum(w * np.log(works(r, a, b)) + (n - w) * np.log(np.maximum(1 - works(r, a, b), 1e-12)) for r, n, w, _ in rows)
    i = np.unravel_index(ll.argmax(), ll.shape)
    ok = ll > ll.max() - 3.0
    return rows, float(a[i]), float(b[i]), (a[ok].min(), a[ok].max(), b[ok].min(), b[ok].max())


def waits(place, deer, chance, n=100_000, seed=0):
    rng, rate = np.random.default_rng(seed), COMES * deer * chance
    share, t, done = works(rate, *RULE[place]), np.zeros(n), np.full(n, np.inf)
    while np.isinf(done).any():
        open_ = np.isinf(done)
        t[open_] += rng.exponential(1 / rate, open_.sum())
        won = open_ & (rng.random(n) < share)
        done[won] = t[won] + GROWS
        t[open_ & ~won] += LASTS
    return share, done


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        for place in RULE:
            rows, a, b, r = fit(place)
            print(f"{place}: alone {a:.3f} ({r[0]:.2f} to {r[1]:.2f}), life {b:.1f} years ({r[2]:.0f} to {r[3]:.0f})")
            for rate, n, w, c in rows:
                print(f"   {c:12s} worked {w} of {n} = {w / n:.0%}, rule {works(rate, a, b):.0%}")
    else:
        for c in sys.argv[3:]:
            share, w = waits(sys.argv[1], float(sys.argv[2]), float(c))
            print(f"{sys.argv[1]}, {sys.argv[2]} deer, chance {c}: a try works in {share:.0%}; a group within 50 years {np.mean(w <= 50):.0%}, within 300 {np.mean(w <= 300):.0%}; years, 10 50 90 %: {np.round(np.quantile(w, (0.1, 0.5, 0.9)))}")
            if float(c) < 1e-6:
                print("   LATE: at 5e-7 twice the groups came that this tells, so true waits are about half as long; below 5e-7 nothing was run (docs/waiting-rule.md)")
