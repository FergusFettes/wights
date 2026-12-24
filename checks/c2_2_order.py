"""2.2 In each draw's worst winter of 1974 to 1985, do hinds of 2 to 8 live better than hind calves, as on Rum? The order is from docs/kept-test.md."""

import numpy as np
from rum import winters

CHECK = dict(id="2.2", mark="in at least 15 of 18 draws, the share asked of 14 and of 17 before", data=["checks/data/rum_rates_building.csv"], licence="Coulson and others 2004, read off figures; look at before a release", kind="open", expected="6 to 12 of 14", levels=["full"], minutes=1)


def run(level, data):
    alive, worst = winters("working")
    calf, prime = (alive[np.arange(len(alive)), worst, k] for k in (0, 2))
    n = int((prime > calf).sum())
    return dict(value=float(n), unit="of 18 draws", better="higher", passed=n >= 15, n=len(alive), note=f"middle draw: calves {np.nanmedian(calf):.2f} alive, hinds of 2 to 8 {np.nanmedian(prime):.2f}; Rum's worst 0.39 and 0.92")
