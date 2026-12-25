"""How readily hinds take live grass in winter, from nitrogen alone, by the rules of docs/predictions.md 119: uv run python scripts/live_by_nitrogen.py"""

from itertools import product

HEATHER = 1.1


def factor(food, heather, sedge, sedge_n, live, dead, stand):
    """Live share of the grass eaten and how many times as readily as it stands. None: more than all live, or less than none."""
    grass = 1 - heather - sedge
    x = ((food - heather * HEATHER - sedge * sedge_n) / grass - dead) / (live - dead)
    return x, (x / (1 - x) * (1 - stand) / stand if 0 < x < 1 else None)


# place: food N low and high; heather; sedges and rushes; their N, between dead and live grass, not counted
for place, foods, heathers, sedges in (
    ("Rum", (1.3, 1.6, 1.7), (0.22,), (0.0, 0.25)),
    ("Glen Feshie", (1.56, 1.6), (0.45, 0.48), (0.11, 0.18)),
):
    print(place)
    for food in foods:
        got = [
            (factor(food, h, s, sn, live * bite, dead, st), st)
            for h, s, sn, live, bite, dead, st in product(
                heathers,
                sedges,
                (1.1, 1.9),
                (1.9, 2.1, 2.4),
                (1.0, 1.1),
                (1.0, 1.1, 1.4),
                (0.09, 0.125, 0.22),
            )
        ]
        shares = sorted(x for (x, _), _ in got)
        for st in (0.09, 0.125, 0.22):
            w = sorted(
                float("inf") if x >= 1 else 0.0 if x <= 0 else f
                for (x, f), s in got
                if s == st
            )
            print(
                f"  food {food} % N, stand {st} live: live share {shares[0]:.2f} to {shares[-1]:.2f}; factor {w[0]:.1f} to {w[-1]:.1f}, middle {w[len(w) // 2]:.1f}"
            )
