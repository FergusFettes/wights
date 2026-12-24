"""3.2 Hinds over a year old in June 1984 over June 1974, all draws, against Rum's count."""

import numpy as np
from rum import runs

CHECK = dict(id="3.2", mark="Rum inside the middle 80 % of draws", data=["checks/data/rum_counts_building.csv"], licence="Coulson and others 2004, read off a figure; look at before a release", kind="open", expected="1.2 to 1.6 in the middle, Rum inside", levels=["full"], minutes=1)


def run(level, data):
    r = np.genfromtxt(data.file("rum_counts_building.csv"), delimiter=",", names=True)
    seen = float(r["female"][10] / r["female"][0])
    h = runs("working")["hinds"]
    lo, mid, hi = np.quantile(h[:, 10] / h[:, 0], (0.1, 0.5, 0.9))
    return dict(value=float(mid), unit="times", better="higher", passed=bool(lo <= seen <= hi), n=len(h), parts={"rum": seen, "low": lo, "high": hi}, note=f"middle 80 % {lo:.2f} to {hi:.2f}, Rum {seen:.2f}")
