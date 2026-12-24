"""2.3 Calves a year old, of those born, middle of all years. Rum's column of winter survival is read as birth to one year: read so, not confirmed (docs/predictions.md 80, 81).
A pass here does not show that calves are right: two errors cancel. In October 0.88 of ours are alive, Rum 0.81; over the first three winters 0.82, Rum 0.87. With winter deaths as Guinness et al. 1978 have them it fails, 0.12 off."""

import numpy as np
from rum import runs

CHECK = dict(id="2.3", mark="within 0.1 of Rum's middle year", data=["checks/data/rum_rates_building.csv"], licence="Coulson and others 2004, read off figures; look at before a release", kind="spent", expected="not told: the column was read anew after the old card was scored", levels=["full"], minutes=1)


def run(level, data):
    rum = np.genfromtxt(data.file("rum_rates_building.csv"), delimiter=",", names=True)[:11]
    seen = np.median((rum["calf_winter_f"] + rum["calf_winter_m"]) / 2)
    born, alive = np.moveaxis(runs("working")["calves"].sum(-1)[:, 1:], -1, 0)  # not the first year, whose May births are the founders'
    share = np.where(born > 4, alive / np.maximum(born, 1), np.nan)
    ours = np.nanmedian(share)
    near = (np.abs(np.nanmedian(share, 1) - seen) <= 0.1).sum()
    return dict(value=float(abs(ours - seen)), unit="off", passed=bool(abs(ours - seen) <= 0.1), n=len(share),
                note=f"ours {ours:.2f}, Rum {seen:.2f}, but two errors cancel: too few die in summer, too many in winter; {near} of {len(share)} bodies near by themselves; the winter rate was set to this column")  # fmt: skip
