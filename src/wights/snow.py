"""Snow on the ground by day and cell, by wold's rule: days drawn round the month's mean, rain or snow by the day's warmth, melt by the degree. For a grower to hand on as Food.snow; off unless asked for.
Copied from wold (experiments/snow_days.py at 2dc70bc), where it lies a third too many days at stations and is right in depth on hills."""

import numpy as np

SPREAD, KEEPS = 2.7, 0.77  # degrees between days of a month, and how much of it one day hands to the next
OFF = np.array([-5.5, -3.75, -2.25, -0.75, 0.75, 2.25, 3.75, 5.5])  # degrees a day is off its month's mean, and its rain over the mean day's
SHARE = np.array([0.35, 0.48, 0.70, 0.88, 1.11, 1.32, 1.49, 1.63])
ALL_SNOW, ALL_RAIN = -1.0, 3.0  # degrees
MELT = 3.51  # mm a day for each degree over 0, in the open
DENSITY = 120.0  # kg per m3


def days(n, rng):
    """Degrees off the month's mean on each of n days, in spells."""
    x = rng.standard_normal(n)
    for i in range(1, n):
        x[i] = KEEPS * x[i - 1] + (1 - KEEPS**2) ** 0.5 * x[i]
    x = x - x.mean()
    return SPREAD * x / max(x.std(), 1e-9)


def month(pack, tas, rain, n, rng):
    """pack: mm of water lying at the start, by cell; tas, rain: the month's mean, degrees, and sum, mm. Returns the pack at the end and cm lying on each day, (..., 31)."""
    off = days(n, rng)
    share = np.interp(off, OFF, SHARE)
    share, deep = share / share.sum(), np.zeros((*np.shape(tas), 31))
    for d in range(n):
        t = tas + off[d]
        pack = pack + rain * share[d] * np.clip((ALL_RAIN - t) / (ALL_RAIN - ALL_SNOW), 0, 1)
        pack = np.maximum(pack - MELT * np.maximum(t, 0), 0)
        deep[..., d] = pack / DENSITY * 100
    return pack, deep
