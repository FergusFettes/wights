"""Births and deaths by age of a herd while it is few, 60 deer on 25 km2 of weald's plants, ten years, May to May (docs/predictions.md 115).
uv run --with "weald @ git+https://github.com/FergusFettes/weald@08528d6" python scripts/few_rates.py OUT DRAW [field=value | field_x=value | seed=other ground, weather and luck ...]  |  python scripts/few_rates.py tell OUT"""

import csv
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path[:0] = ["scripts", "checks"]
NAMES = ("calve at three", "calve later", "born alive in October", "winter", "second year", "two to eight", "nine and over")
FROM = 2  # years left out: the herd is put down without calves


def growth(three, later, summer, winter, second, prime, old):
    """Yearly growth, log, of a herd at its settled ages with these rates of hinds; half of the born are hinds, none is over 16."""
    A = np.zeros((17, 17))
    for age in range(16):  # the age she has in May; her calf is a year old the next May
        bears = 0 if age < 2 else three if age == 2 else later
        A[0, age] = 0.5 * bears * summer * winter  # row 0: a year old nearly, age 0 in May is 11 months
        A[age + 1, age] = second if age == 0 else prime if age < 8 else old
    return np.log(np.abs(np.linalg.eigvals(A)).max())


def run(out, draw, more):
    from joint import build, draws, winter
    from rum import BODY

    from wights import Herd
    from wights.start import founders
    from wights.wealdplants import WealdPlants

    seed = draw % 5 + int(more.pop("seed", 0))
    s, p = winter(*build(draws()[draw]))
    s = s._replace(**BODY["working"])
    s = s._replace(**{k: v for k, v in more.items() if k in s._fields}, **{k[:-2]: getattr(s, k[:-2]) * v for k, v in more.items() if k.endswith("_x")})
    p = replace(p, **{k: v for k, v in more.items() if k not in s._fields and not k.endswith("_x")})
    sq = WealdPlants(5000.0, 100.0, seed, p)
    h = Herd(sq.land, sq.standing(5), seed, 5, s)
    founders(h, 60, seed, 0.55)
    rows, born = [], []
    for t in range(12 * 10 + 11):
        m, a = h.month % 12, h.a
        f, age = a["sex"] == 0, np.floor(h.years).astype(int)
        if m == 4:
            here = a["ident"].copy()
            if rows and rows[-1]:
                r = rows[-1]
                r[3] = (np.isin(r[3], here).sum(), len(r[3]))
                r[4:7] = [(np.isin(w, here).sum(), len(w)) for w in r[4:7]]
            if t < 12 * 10:
                w2, w3 = a["ident"][f & (age == 2)].copy(), a["ident"][f & (age > 2)].copy()
                rows.append([w2, w3, None, None, *(a["ident"][f & c].copy() for c in (age == 0, (age >= 1) & (age < 8), age >= 8)), (f & (age >= 1)).sum()])
                first, born = h.next_id, []
        if m == 9 and rows and rows[-1][2] is None:
            r, new = rows[-1], (a["ident"] >= first)
            dams = {int(x) for x in np.r_[a["dam"][new], born]}
            n = int(new.sum()) + len(born)
            r[0], r[1] = ((sum(int(i) in dams for i in w), len(w)) for w in r[:2])
            r[2], r[3] = (int(new.sum()), n), a["ident"][new & f].copy()
        o = h.step(sq.food(h.month, h.standing))
        if rows and rows[-1][2] is None:
            born += [d[7] for d in o.deaths if d[1] >= first]
    full = [r[:7] for r in rows if isinstance(r[4], tuple)]
    Path(out).mkdir(parents=True, exist_ok=True)
    np.savez(Path(out) / f"{draw}.npz", rates=np.array(full, float), hinds=np.array([r[7] for r in rows if len(r) == 8], float))


def tell(out):
    rum = {k: np.array([float(r[k]) for r in csv.DictReader(open("checks/data/rum_rates_building.csv"))][:3]) for k in ("birth_age3", "birth_over3", "calf_summer_f", "calf_summer_m", "calf_winter_f", "yearling_f", "prime_f", "old_f")}
    summer = (rum["calf_summer_f"] + rum["calf_summer_m"]) / 2
    real = [rum["birth_age3"].mean(), rum["birth_over3"].mean(), summer.mean(), 0.87, rum["yearling_f"].mean(), rum["prime_f"].mean(), rum["old_f"].mean()]
    Z = {int(p.stem): np.load(p) for p in Path(out).glob("*.npz")}
    each = np.array([z["rates"][FROM:].sum(0) for z in Z.values()])
    seen = np.array([np.polyfit(np.arange(len(z["hinds"]) - FROM), np.log(np.maximum(z["hinds"][FROM:], 0.5)), 1)[0] for z in Z.values()])
    rate = each[..., 0] / np.maximum(each[..., 1], 1)
    told = np.array([growth(*r) for r in rate])
    few = seen >= 0.144
    ours = np.median(rate, 0)
    print(f"{len(Z)} bodies; growth seen, middle {np.median(seen):.3f}; by its own rates {np.median(told):.3f}, rank correlation {np.corrcoef(np.argsort(np.argsort(seen)), np.argsort(np.argsort(told)))[0, 1]:.2f}; Rum's rates of 1974 to 1976 give {growth(*real):.3f}; seen at 0.144: {few.sum()}")
    print("| | Rum | ours, middle (10 to 90 %) | those that pass | growth with Rum's rate put in, middle | bodies then at 0.144 |\n" + "|---" * 6 + "|")
    for k, name in enumerate(NAMES):
        put = rate.copy()
        put[:, k] = real[k]
        g = np.array([growth(*r) for r in put])
        lo, hi = np.quantile(rate[:, k], (0.1, 0.9))
        print(f"| {name} | {real[k]:.2f} | {ours[k]:.2f} ({lo:.2f} to {hi:.2f}) | {np.median(rate[few, k]) if few.any() else np.nan:.2f} | {np.median(g):.3f} ({np.median(g - told):+.3f}) | {(g >= 0.144).sum()} |")


if __name__ == "__main__":
    if sys.argv[1] == "tell":
        tell(sys.argv[2])
    else:
        run(sys.argv[1], int(sys.argv[2]), {k: float(v) for k, v in (a.split("=") for a in sys.argv[3:])})
