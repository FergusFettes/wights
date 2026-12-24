"""2.1 Hinds of 2 to 8 alive from October to June in the worst winter of 1974 to 1985: the middle draw, working body."""

import numpy as np
from bodies import DRAWS
from rum import winters

CHECK = dict(id="2.1", mark="0.85 or more, the level docs/kept-test.md holds them to", data=["checks/data/rum_rates_building.csv"], licence="Coulson and others 2004, read off figures; look at before a release", kind="open", expected="0.65 to 0.80", levels=["full"], minutes=1)


def run(level, data):
    seen = np.nanmin(np.genfromtxt(data.file("rum_rates_building.csv"), delimiter=",", names=True)["prime_f"])
    v = {}
    for body in ("working", "default"):
        alive, worst = winters(body)
        v[body] = alive[np.arange(len(alive)), worst, 2]
    mid = float(np.median(v["working"]))
    return dict(value=mid, unit="alive", better="higher", passed=mid >= 0.85, n=len(DRAWS), parts={"rum": float(seen), "default_body": float(np.median(v["default"])), "draws_at_the_mark": int((v["working"] >= 0.85).sum())}, note=f"Rum's worst {seen:.2f}; {(v['working'] >= 0.85).sum()} of {len(DRAWS)} draws at the mark; default body {np.median(v['default']):.2f}")
