"""2.3 Calves a year old, of those born, middle of all years. Rum's column of winter survival is read as birth to one year: read so, not confirmed (docs/predictions.md 80, 81).
The rates of loss in summer and in the first winter are set to the same island, calves born 1971 to 1976 (82), so this shows agreement, not foresight.
Right on average, blind to the bad years: Rum's calves fell to under a half for three years, 1980 to 1982, and came back; ours hardly move."""

import numpy as np
from rum import runs

CHECK = dict(id="2.3", mark="within 0.1 of Rum's middle year", data=["checks/data/rum_rates_building.csv"], licence="Coulson and others 2004, read off figures; look at before a release", kind="spent", expected="not told: the column was read anew after the old card was scored", levels=["full"], minutes=1)


def run(level, data):
    rum = np.genfromtxt(data.file("rum_rates_building.csv"), delimiter=",", names=True)[:11]
    seen = np.median((rum["calf_winter_f"] + rum["calf_winter_m"]) / 2)
    born, alive = np.moveaxis(runs("working")["calves"].sum(-1)[:, 1:], -1, 0)  # not the first year, whose May births are the founders'
    share = np.where(born > 4, alive / np.maximum(born, 1), np.nan)
    ours = np.nanmedian(share)
    by_year = np.nanmedian(share, 0)
    near = (np.abs(np.nanmedian(share, 1) - seen) <= 0.1).sum()
    return dict(value=float(abs(ours - seen)), unit="off", passed=bool(abs(ours - seen) <= 0.1), n=len(share),
                note=f"ours {ours:.2f}, Rum {seen:.2f}, {near} of {len(share)} bodies near by themselves; right on average, blind to bad years: worst year {by_year.min():.2f}, Rum {((rum['calf_winter_f'] + rum['calf_winter_m']) / 2).min():.2f}; the same island and years in part set the rates")  # fmt: skip
