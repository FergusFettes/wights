"""2.3 Calves a year old, of those born, middle of all years but each draw's worst. Rum's column of winter survival is read as birth to one year: read so, not confirmed (docs/predictions.md 80, 81)."""

import numpy as np
from rum import runs

CHECK = dict(id="2.3", mark="within 0.1 of Rum's middle year", data=["checks/data/rum_rates_building.csv"], licence="Coulson and others 2004, read off figures; look at before a release", kind="open", expected="0.05 to 0.12 off", levels=["full"], minutes=1)


def run(level, data):
    rum = np.genfromtxt(data.file("rum_rates_building.csv"), delimiter=",", names=True)[:11]
    seen = np.median((rum["calf_winter_f"] + rum["calf_winter_m"]) / 2)
    born, alive = np.moveaxis(runs("working")["calves"].sum(-1)[:, 1:], -1, 0)  # not the first year, whose May births are the founders'
    share = np.where(born > 4, alive / np.maximum(born, 1), np.nan)
    worst = np.nanargmin(share, 1)
    ours = np.nanmedian(np.where(np.arange(share.shape[1])[None] != worst[:, None], share, np.nan))
    return dict(value=float(abs(ours - seen)), unit="off", passed=bool(abs(ours - seen) <= 0.1), n=len(share), note=f"ours {ours:.2f}, Rum {seen:.2f}; the column read as birth to one year, not confirmed")
