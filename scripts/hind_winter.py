"""What hinds of 5 to 10 carry and burn through winter where deer are few, against those shot on Rum (Mitchell 1976; docs/predictions.md 116).
uv run --with "weald @ git+https://github.com/FergusFettes/weald@08528d6" python scripts/hind_winter.py OUT BODY [field=value | field_x=value ...]  |  python scripts/hind_winter.py tell OUT"""

import csv
import os
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path[:0] = ["scripts", "checks"]
YEARS, FROM = 10, 2
MONTHS = (9, 10, 11, 0, 1, 2, 3)
DAYS = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
F = Path(os.environ.get("REPORTS", "reports")) / "library/red-deer-hinds-by-month.csv"


def run(out, body, more):
    """Rows: with a calf or not, month; count, kg, kg of fat, lean over the best lean, MJ a day the body gave per kg^0.75; then the whole herd's eaten, upkeep, cold, walk and womb by month."""
    from joint import build, draws, winter
    from rum import BODY

    from wights import Herd
    from wights.start import founders
    from wights.wealdplants import WealdPlants

    s, p = winter(*build(draws()[body]))
    s = s._replace(**BODY["working"])
    s = s._replace(**{k: v for k, v in more.items() if k in s._fields}, **{k[:-2]: getattr(s, k[:-2]) * v for k, v in more.items() if k.endswith("_x")})
    p = replace(p, **{k: v for k, v in more.items() if k not in s._fields and not k.endswith("_x")})
    sq = WealdPlants(5000.0, 100.0, body % 5, p)
    h = Herd(sq.land, sq.standing(5), body % 5, 5, s)
    founders(h, 60, body % 5, 0.55)
    hinds, herd = np.zeros((2, 12, 5)), np.zeros((12, 6))
    for t in range(12 * YEARS):
        m, late = h.month % 12, t >= 12 * FROM
        a, kg, yr = h.a, h.kg, h.years
        f = (a["sex"] == 0) & (yr >= 5) & (yr < 11)
        with_calf, fat = a["calf"] >= 0, h.fat_share * kg
        before = dict(zip(a["ident"], a["lean"] + a["fat"]))
        rows = [(int(i), int(not c), w, x) for i, c, w, x in zip(a["ident"][f], with_calf[f], kg[f], fat[f])]
        met, book = (kg**0.75).sum(), h.book.copy()
        h.step(sq.food(h.month, h.standing))
        if not late:
            continue
        now = dict(zip(h.a["ident"], h.a["lean"] + h.a["fat"]))
        for i, c, w, x in rows:
            gave = (before[i] - now[i]) / 1e6 / DAYS[m] / w**0.75 if i in now else np.nan
            hinds[c, m, :3] += 1, w, x
            if gave == gave:
                hinds[c, m, 3:] += 1, gave
        d = (h.book - book) / 1e6
        herd[m] += met * DAYS[m], *d[:5]
    Path(out).mkdir(parents=True, exist_ok=True)
    np.savez(Path(out) / f"{body}.npz", hinds=hinds, herd=herd, keep=s.keep_winter)


def tell(out):
    v = {(r["class"], r["item"], r["period"]): float(r["mean"]) for r in csv.DictReader(open(F)) if r["mean"]}
    Z = [np.load(p) for p in sorted(Path(out).glob("*.npz"), key=lambda p: int(p.stem))]
    H = np.array([z["hinds"] for z in Z])
    kg, fat, gave = H[..., 1] / H[..., 0], H[..., 2] / H[..., 0], H[..., 4] / H[..., 3]

    def mid(x):
        return "  ".join(f"{q:6.2f}" for q in np.nanmedian(x[:, MONTHS], 0))

    print(len(Z), "bodies; months", MONTHS, "0 = January, at the start of each")
    for c, name in enumerate(("milk hind", "yeld hind")):
        real = [v.get((name, "live_weight_less_blood_kg", p), np.nan) for p in ("Oct", "Nov", "Feb", "Mar", "Apr/May")]
        kid = [v.get((name, "kidney_fat_g", p), np.nan) for p in ("Oct", "Nov", "Feb", "Mar", "Apr/May")]
        print(f"{name}\n  kg      {mid(kg[:, c])}\n  fat kg  {mid(fat[:, c])}\n  fat %   {mid(100 * fat[:, c] / kg[:, c])}\n  body gave, MJ a day per kg^0.75 {mid(gave[:, c])}\n  Rum, Oct Nov Feb Mar Apr/May: kg {real}; kidney fat g {kid}")
    T = np.array([z["herd"] for z in Z])
    for k, name in enumerate(("eaten", "upkeep", "cold", "walk", "womb"), 1):
        print(f"whole herd, {name:7s} {mid(T[..., k] / T[..., 0])}")
    print("keep_winter", np.median([z["keep"] for z in Z]))


if __name__ == "__main__":
    if sys.argv[1] == "tell":
        tell(sys.argv[2])
    else:
        run(sys.argv[1], int(sys.argv[2]), {k: float(x) for k, x in (a.split("=") for a in sys.argv[3:])})
