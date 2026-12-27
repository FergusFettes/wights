"""Live weight by sex and age in October on Rum's ground, 1979 to 1984, against deer shot at Glen Feshie (Mitchell and others 1977, table 8), and hinds calving at three by number of hinds (docs/predictions.md 104).
uv run --with "weald @ git+https://github.com/FergusFettes/weald@08528d6" python scripts/by_age.py run OUT DRAW [field_x=value ...] | python scripts/by_age.py tell OUT ..."""

import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path[:0] = ["scripts", "checks"]
# carcase over live weight: hinds from Albon and others 1983, 0.66 dry and 0.60 in milk; stags and all under two 0.7, assumed
HIND = np.array([36 / 0.7, 47 / 0.66, 51 / 0.66, 52 / 0.66, 54 / 0.66, 56 / 0.66, 55 / 0.66, 55 / 0.66])  # one to eight, without a calf
MILK = np.array([44, 46, 48, 48, 47, 46]) / 0.60  # three to eight
STAG = np.array([38, 49, 67, 74, 82, 82, 85, 85]) / 0.7


def run(out, draw, more):
    from joint import build, draws, tiree, winter
    from rum import BODY

    from wights import Herd
    from wights.standin import AIR
    from wights.start import founders
    from wights.wealdplants import WealdPlants

    s, p = winter(*build(draws()[draw]))
    s = s._replace(**BODY["working"])._replace(one_day=1)
    s = s._replace(**{k[:-2]: getattr(s, k[:-2]) * v if k.endswith("_x") else v for k, v in more.items() if k.endswith("_x")}, **{k: v for k, v in more.items() if not k.endswith("_x")})
    sq = WealdPlants(5000.0, 100.0, draw % 5, replace(p, stand=1.0, thick=1.0), tiree() | {(1986, m): AIR[m] for m in range(12)})
    h = Herd(sq.land, sq.standing(5), draw % 5, 12 * 1974 + 5, s)
    founders(h, 430, draw % 5, 88 / 206)
    kg, calving = np.zeros((11, 3, 9, 2)), np.zeros((11, 5))
    for y in range(11):
        calving[y, 0] = ((h.a["sex"] == 0) & (h.years >= 1)).sum() / 25
        for m in range(12):
            a = h.a
            if m == 4:
                f, age = a["sex"] == 0, np.floor(h.years + 0.2).astype(int)
                for q, c in enumerate((f & (a["calf"] < 0), f & (a["calf"] >= 0), ~f)):
                    for k in range(9):
                        w = h.kg[c & (age == k)]
                        kg[y, q, k] = w.sum(), len(w)
                two, old = a["ident"][f & (age == 2)].copy(), a["ident"][f & (age > 2)].copy()
            if m == 11:
                alive, first = a["ident"].copy(), h.next_id
            h.step(sq.food(h.month, h.standing))
        dams = np.union1d(h.a["dam"][h.a["ident"] >= first], h.a["ident"][h.a["conceived"] >= 0])
        calving[y, 1:] = [n for w in (two, old) for w in [w[np.isin(w, alive)]] for n in (np.isin(w, dams).sum(), len(w))]
    Path(out).mkdir(parents=True, exist_ok=True)
    np.savez(Path(out) / f"{draw}.npz", kg=kg, calving=calving)


def tell(out):
    Z = [np.load(p) for p in sorted(Path(out).glob("*.npz"))]
    k = sum(z["kg"][5:] for z in Z).sum(0)
    w = k[..., 0] / np.maximum(k[..., 1], 1)
    off = lambda x, y: np.round(100 * (x / y - 1)).astype(int)  # noqa: E731
    print(out, len(Z), "bodies; % too heavy: hinds without, one to eight", off(w[0, 1:], HIND), "| in milk, three to eight", off(w[1, 3:], MILK), "| stags, one to eight", off(w[2, 1:], STAG))
    c = np.concatenate([z["calving"][1:] for z in Z])
    print("   calve at three, and later, by hinds per km2:", *(f"{lo}-{hi}: {b[1] / max(b[2], 1):.2f} {b[3] / max(b[4], 1):.2f};" for lo, hi in ((5, 8), (8, 10), (10, 13), (13, 17), (17, 40)) for b in [c[(c[:, 0] >= lo) & (c[:, 0] < hi)].sum(0)] if b[2]), "| hinds x", np.round(np.median([z["calving"][-1, 0] / z["calving"][0, 0] for z in Z]), 2))


if __name__ == "__main__":
    if sys.argv[1] == "tell":
        for o in sys.argv[2:]:
            tell(o)
    else:
        run(sys.argv[2], int(sys.argv[3]), {k: float(v) for k, v in (a.split("=") for a in sys.argv[4:])})
