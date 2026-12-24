"""2.3 Hind calves alive from October to June, middle of all winters but each draw's worst."""

import numpy as np
from rum import winters

CHECK = dict(id="2.3", mark="within 0.1 of Rum's middle year", data=["checks/data/rum_rates_building.csv"], licence="Coulson and others 2004, read off figures; look at before a release", kind="open", expected="0.05 to 0.12 off", levels=["full"], minutes=1)


def run(level, data):
    seen = np.median(np.genfromtxt(data.file("rum_rates_building.csv"), delimiter=",", names=True)["calf_winter_f"])
    alive, worst = winters("working")
    ours = np.nanmedian(np.where(np.arange(11)[None] != worst[:, None], alive[:, :, 0], np.nan))
    return dict(value=float(abs(ours - seen)), unit="off", passed=bool(abs(ours - seen) <= 0.1), n=len(alive), note=f"ours {ours:.2f}, Rum {seen:.2f}")
