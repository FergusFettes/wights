"""3.1 Share of hinds with a living calf that calve again, lost for each hind more per km2: a line through each draw's years, the middle draw."""

import numpy as np
from rum import runs

CHECK = dict(id="3.1", mark="0.04 to 0.08, as told before the breeding rule was tried", data=["checks/data/rum_calving_1985paper.csv"], licence="Clutton-Brock, Major & Guinness 1985, table 1; facts read off a table", kind="spent", expected="0.02 to 0.04", levels=["full"], minutes=1)


def run(level, data):
    r = np.genfromtxt(data.file("rum_calving_1985paper.csv"), delimiter=",", names=True)
    line = lambda x, y: -np.polyfit(x, y, 1)[0]  # noqa: E731
    z, v, few, many = runs("working"), {1: [], 3: []}, np.zeros(2), np.zeros(2)
    for hinds, b in zip(z["hinds"][:, :11] / 25, z["bred"]):
        ok = (b[:, 0] > 9) & (b[:, 2] > 9)
        if ok.sum() > 4:
            for k in v:
                v[k].append(line(hinds[ok], b[ok, k] / b[ok, k - 1]))
        few += b[hinds < 9, :2].sum(0)
        many += b[hinds > 12.5, :2].sum(0)
    milk, yeld = (float(np.median(v[k])) for k in (1, 3))
    again = np.median(np.random.default_rng(1).choice(v[1], (4000, len(v[1]))), 1)
    lo, hi = np.quantile(again, (0.05, 0.95))
    seen = [line(r["hinds"] / 12, r[k]) for k in ("milk_calving", "yeld_calving")]
    return dict(value=milk, unit="lost a hind more", better="higher", passed=0.04 <= milk <= 0.08, n=len(v[1]), parts={"rum": seen[0], "yeld": yeld, "rum_yeld": seen[1]}, note=f"bodies drawn again {lo:.3f} to {hi:.3f}; Rum {seen[0]:.3f}; without a calf {yeld:.3f}, Rum {seen[1]:.3f}; calving when few and many {few[1] / max(few[0], 1):.2f}, {many[1] / max(many[0], 1):.2f}, Rum 0.82, 0.41")
