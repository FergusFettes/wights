"""Rum's open years, 1974 to 1985, on weald's plants with Tiree's weather: what cards 2 and 3 score. The draws of checks/bodies.py.
Bodies: `working` (breed=1, build=0.08) and `default`. Each run is kept under the mark of the code that made it, so a card never tells of older code.
uv run --with "weald @ git+https://github.com/FergusFettes/weald@08528d6" python checks/rum.py BODY[,field=value] DRAW..."""

import hashlib
import json
import sys
from dataclasses import replace
from importlib.metadata import distribution
from pathlib import Path

import numpy as np
from bodies import DRAWS

ROOT = Path(__file__).parents[1]
WEALD = "08528d6"  # 28d4b57 before weald's history was cleaned, the same code; to go on it is to run every body again
BODY = {"default": {}, "working": {"breed": 1.0, "build": 0.08, "womb_size": 0.75}}  # another is told as working,field=value
CODE = [ROOT / "src/wights" / f"{m}.py" for m in ("engine", "herd", "species", "start", "standin", "wealdplants")] + [ROOT / "scripts/joint.py", Path(__file__)]


def mark():
    return hashlib.sha256(b"".join(p.read_bytes() for p in CODE)).hexdigest()[:10]


def fields(body):
    first, *rest = body.split(",")
    return BODY[first] | {k: float(v) for k, v in (a.split("=") for a in rest)}


def path(body, draw):
    return ROOT / "out/cards" / f"rum_{mark()}_{body}_{draw}.npz"


def live(body, draw):
    """By year from June: deer in October and those lost by the next June (sex; calf, yearling, 2 to 8, older); hinds over a year in June; milk and yeld hinds over three, and of them calving; calves born since the May before, and of them alive at the end of this one; calves dead from October to May by cause."""
    sys.path.insert(0, str(ROOT / "scripts"))
    from joint import build, draws, measured, tiree

    from wights import Herd
    from wights.standin import AIR
    from wights.start import founders
    from wights.wealdplants import WealdPlants

    weather = tiree() | {(1986, m): AIR[m] for m in range(12)}
    s, p = build(draws()[draw])
    f = fields(body)
    s = s._replace(**{k[:-2]: getattr(s, k[:-2]) * f.pop(k) for k in list(f) if k.endswith("_x")})  # frail_x, keep_winter_x: the draw's own, times that
    p = replace(p, **{k: f.pop(k) for k in list(f) if k in vars(p)})  # a field of the supply, patch say, may be named too
    p = measured(p) if p.worth else p
    sq = WealdPlants(5000.0, 100.0, draw % 5, p, weather)
    h = Herd(sq.land, sq.standing(5), draw % 5, 12 * 1974 + 5, s._replace(**f))
    founders(h, 430, draw % 5, 88 / 206)
    n, lost, hinds, bred = np.zeros((11, 2, 4)), np.zeros((11, 2, 4)), np.zeros(12), np.zeros((11, 4))
    calves, why, since = np.zeros((11, 2, 2)), np.zeros((11, 5)), h.next_id
    for y in range(11):
        hinds[y] = ((h.a["sex"] == 0) & (h.years >= 1)).sum()
        for m in range(12):
            a = h.a
            if m == 4:  # the first of October
                who, sex, age = a["ident"].copy(), a["sex"].copy(), np.digitize(h.years, (1, 2, 9))
                np.add.at(n[y], (sex, age), 1)
                f = (sex == 0) & (h.years > 3)
                sort = [who[f & (a["calf"] >= 0)], who[f & (a["calf"] < 0)]]
            if m == 11:
                alive, first = a["ident"].copy(), h.next_id
            d = h.step(sq.food(h.month, h.standing)).deaths
            if m >= 4:
                np.add.at(why[y], d[np.isin(d[:, 1], who[age == 0]), 2], 1)
            np.add.at(calves[y, 0], d[(d[:, 1] >= since) & (d[:, 1] < (first if m == 11 else np.inf)), 5], 1)
        a = h.a
        young = a["sex"][(a["ident"] >= since) & (a["ident"] < first)]
        calves[y] += np.bincount(young, minlength=2)
        since = first
        gone = ~np.isin(who, h.a["ident"])
        np.add.at(lost[y], (sex[gone], age[gone]), 1)
        dams = np.union1d(h.a["dam"][h.a["ident"] >= first], h.a["ident"][h.a["conceived"] >= 0])
        for k, w in enumerate(sort):
            w = w[np.isin(w, alive)]
            bred[y, 2 * k : 2 * k + 2] = len(w), np.isin(w, dams).sum()
    hinds[11] = ((h.a["sex"] == 0) & (h.years >= 1)).sum()
    return dict(n=n, lost=lost, hinds=hinds, bred=bred, calves=calves, why=why)


def runs(body, draws=DRAWS):
    """Every draw's run by today's code, stacked; FileNotFoundError, which a card prints as NOT RUN, if any is wanting."""
    if gone := [d for d in draws if not path(body, d).exists()]:
        raise FileNotFoundError(f"{len(gone)} of {len(draws)} runs by today's code: checks/rum.py {body} {' '.join(map(str, gone))}")
    z = [np.load(path(body, d)) for d in draws]
    return {k: np.array([q[k] for q in z]) for k in ("n", "lost", "hinds", "bred", "calves")}


def winters(body, draws=DRAWS):
    """Alive by class (draw, year, class), hinds; and each draw's worst year for hinds."""
    r = runs(body, draws)
    n, lost = r["n"][:, :, 0], r["lost"][:, :, 0]
    alive = np.where(n > 4, 1 - lost / np.maximum(n, 1), np.nan)
    worst = (lost[:, :, 1:].sum(-1) / np.maximum(n[:, :, 1:].sum(-1), 1)).argmax(1)
    return alive, worst


if __name__ == "__main__":
    if not (has := json.loads(distribution("weald").read_text("direct_url.json"))["vcs_info"]["commit_id"]).startswith(WEALD):
        sys.exit(f"weald {has[:7]} is installed, {WEALD} wanted")
    (ROOT / "out/cards").mkdir(parents=True, exist_ok=True)
    for d in map(int, sys.argv[2:]):
        if not path(sys.argv[1], d).exists():
            np.savez(path(sys.argv[1], d), **live(sys.argv[1], d))
