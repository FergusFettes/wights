"""Small groups on empty ground with nobody ever joining them, fifty years on weald's plants (docs/predictions.md 57).
scripts/first_fifty.py NAME DRAW... [field=value ...] [tries=2] [first=0]     out/fifty/<NAME>_<draw>.npz: by party and try, each November: deer, hinds of two or more, stags of three or more, births in the year
scripts/first_fifty.py tell NAME     of runs named NAMEa and NAMEb"""

import sys
from pathlib import Path

import numpy as np

# sex, age in years; 0: drawn from 2 to 10, None: either
PARTIES = {
    "hind in calf": [(0, 0)],
    "she with calf and yearling": [(0, 0), (None, 0.4), (None, 1.4)],
    "hind in calf and stag": [(0, 0), (1, 0)],
    "three hinds and a calf": [(0, 0), (0, 0), (0, 1.4), (None, 0.4)],
    "the same and a stag": [(0, 0), (0, 0), (0, 1.4), (None, 0.4), (1, 0)],
}
KG = ([0.4, 1.4, 2.4, 3.4, 5.4], [35, 51, 67, 72, 76], [38, 54, 70, 95, 117])
YEARS, SIDE = 50, 5000.0


def live(species, supply, party, seed):
    from wights import Herd
    from wights.engine import built
    from wights.wealdplants import WealdPlants

    sq = WealdPlants(SIDE, 100.0, seed, supply)
    h = Herd(sq.land, sq.standing(5), seed, 5, species)
    for _ in range(5):
        h.step(sq.food(h.month, h.standing))
    rng = np.random.default_rng([seed, 57])
    sex = np.array([rng.integers(2) if s is None else s for s, _ in party])
    age = np.array([a or rng.integers(3, 11) - 0.6 for _, a in party])
    kg = np.where(sex == 1, np.interp(age, KG[0], KG[2]), np.interp(age, KG[0], KG[1]))
    kg = kg * [built(species, seed, h.next_id + i) for i in range(len(sex))]
    h.add(sex, np.round(age * 365).astype(int), kg, 0.08, np.full(len(sex), SIDE / 2), np.full(len(sex), SIDE / 2))
    h.a["conceived"][(h.a["sex"] == 0) & (h.years >= 2)] = 285
    out = np.zeros((YEARS + 1, 4), int)
    out[0] = h.n, (h.years[h.a["sex"] == 0] >= 2).sum(), (h.years[h.a["sex"] == 1] >= 3).sum(), 0
    for y in range(1, YEARS + 1):
        born = sum(h.step(sq.food(h.month, h.standing)).births if h.n else 0 for _ in range(12))
        if h.n == 0:
            break
        out[y] = h.n, (h.years[h.a["sex"] == 0] >= 2).sum(), (h.years[h.a["sex"] == 1] >= 3).sum(), born
    return out


def tell(name):
    z = [np.load(f) for f in Path("out/fifty").glob(f"{name}[ab]_*.npz")]
    v = np.concatenate([q["out"] for q in z], 1)  # party, try, year, column
    for k, party in enumerate(PARTIES):
        n = v[k, :, :, 0]
        alive = n[:, -1] > 0
        p, t = alive.mean(), len(n)
        end = (n > 0).sum(1)[~alive]
        most = n.max(1)[~alive]
        at = [np.median(n[alive, y]) if alive.any() else np.nan for y in (10, 25, 50)]
        print(f"{party:28s}{t:3d} tries: alive after 50 years {p:.0%} (give or take {1.96 * np.sqrt(max(p * (1 - p), 1 / t) / t):.0%}); the lost went after {np.median(end) if len(end) else np.nan:.0f} years in the middle, latest {end.max() if len(end) else 0}, with at most {most.max() if len(most) else 0} deer; the living have {at[0]:.0f}, {at[1]:.0f}, {at[2]:.0f} deer at 10, 25, 50 years")
    big = np.concatenate([n for n in v[..., 0]])
    for lo, hi in ((1, 3), (3, 6), (6, 11), (11, 21), (21, 51), (51, 999)):
        q = (big[:, :-1] >= lo) & (big[:, :-1] < hi)
        gone = q & (big[:, 1:] == 0)
        later = [(b[y:] > 0).all() for b in big for y in [int(np.argmax((b >= lo) & (b < hi)))] if ((b >= lo) & (b < hi)).any()]
        print(f"  {lo} to {hi - 1} deer: {gone.sum()} of {q.sum()} years were the last; of {len(later)} herds first seen at that number {np.mean(later):.0%} lived to the end" if q.any() else f"  {lo} to {hi - 1}: none")


if __name__ == "__main__":
    if sys.argv[1] == "tell":
        tell(sys.argv[2])
    else:
        from joint import build, draws

        Path("out/fifty").mkdir(parents=True, exist_ok=True)
        change = {k: float(x) for k, x in (a.split("=") for a in sys.argv[2:] if "=" in a)}
        tries, first = int(change.pop("tries", 2)), int(change.pop("first", 0))
        for i in (int(a) for a in sys.argv[2:] if "=" not in a):
            s, p = build(draws()[i])
            np.savez(f"out/fifty/{sys.argv[1]}_{i}.npz", out=np.array([[live(s._replace(**change), p, party, 100 * i + t) for t in range(first, first + tries)] for party in PARTIES.values()]))
