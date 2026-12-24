"""1.1 Live weight of stags and hinds of 5 to 10 and of calves, by month, in a full herd, against deer shot on crowded Scottish hills (docs/predictions.md, end of round 2). The numbers for growing were moved until weights like these fitted: a pass is no proof. Until 24 December every class was read as carcase over 0.7, which has no source for hinds."""

import numpy as np

from wights import RED_DEER, Herd
from wights.standin import Square
from wights.start import founders

# carcase over live weight: hinds from Albon and others 1983; stags and calves assumed
SHARE = {"stag": 0.7, "yeld": 0.66, "milk": 0.60, "calf": 0.7}
CHECK = dict(id="1.1", mark="typical error under a tenth, full herd", data=["checks/data/mitchell1977_table9.csv"], licence="Mitchell, Staines & Welch 1977, table 9, Albon and others 1983 for live weight; facts read off tables", kind="spent", expected="0.10 to 0.15", levels=["full"], minutes=1)
WHEN = (5, 8, 9, 10, 1, 2, 3)  # the month at whose end each sample falls


def weights(side, start, years, skip):
    kg, hits = np.zeros((4, 12)), np.zeros((4, 12))
    sq = Square(side, seed=0)
    h = Herd(sq.land, sq.standing(5), 0, 5, RED_DEER._replace(breed=1.0, build=0.08, womb_size=0.75))
    founders(h, start, 0)
    for t in range(years * 12):
        m = h.step(sq.food(h.month, h.standing)).month % 12
        if t < skip * 12:
            continue
        y, stag, calf = h.years, h.a["sex"] == 1, h.a["calf"] >= 0
        prime = (y >= 5) & (y < 11)
        for k, q in enumerate((stag & prime, ~stag & prime & ~calf, ~stag & prime & calf, y < 1)):
            kg[k, m] += h.kg[q].sum()
            hits[k, m] += q.sum()
    return (kg / np.maximum(hits, 1))[:, WHEN], h.n / (side / 1000) ** 2


def run(level, data):
    rows = [r.split(",") for r in data.file("mitchell1977_table9.csv").read_text().splitlines()[1:]]
    seen = np.array([[float(v) / SHARE[r[0]] for v in r[1:]] for r in rows])
    full, crowd = weights(5000.0, 600, 40, 20)
    thin, _ = weights(10_000.0, 150, 9, 3)
    off, roomy = np.log(full / seen), np.log(thin / seen)
    old = np.log(full * 0.7 / (seen * np.array([[SHARE[r[0]]] for r in rows])))
    err = float(np.sqrt((off**2).mean()))
    parts = {r[0]: float(np.exp(o.mean()) - 1) for r, o in zip(rows, off)} | {"thin_herd_error": float(np.sqrt((roomy**2).mean())), "deer_per_km2": crowd}
    return dict(value=err, unit="log error", passed=err < 0.1, n=28, parts=parts, note=", ".join(f"{k} {v:+.0%}" for k, v in list(parts.items())[:4]) + f"; {np.sqrt((old**2).mean()):.2f} with 0.7 for every class, {parts['thin_herd_error']:.2f} in a herd with room")
