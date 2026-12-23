"""Growth when few and a hundred years, for a named change against the 17 draws as they were. scripts/long_tell.py NAME..."""

import sys

import numpy as np

GOOD = (0, 3, 5, 6, 8, 11, 12, 13, 18, 20, 22, 23, 27, 31, 32, 35, 39)
MARK = 0.144  # Rum's hinds, 1971 to 1976
q = lambda v: np.round(np.nanquantile(v, (0.1, 0.5, 0.9)), 2)  # noqa: E731


def tell(name, few, v):
    r = np.array([np.polyfit(np.arange(8), np.log(np.maximum(x[2:10, 1], 0.5)), 1)[0] for x in few])
    s = [np.median([x[i : i + 12].max() / max(x[i : i + 12].min(), 1) for i in range(20, 89)]) for x in v[:, :, 0]]
    print(f"{name}: hinds when few grow {q(r)}, {(r >= MARK).sum()} of {len(r)} at the mark or over; 100 years: died out {(v[:, -1, 0] == 0).sum()}, deer per km2 {q(np.median(v[:, 20:, 0], 1) / 25)}, swing {q(s)}, worst year's fall {q((v[:, 21:, 0] / np.maximum(v[:, 20:-1, 0], 1)).min(1))}, prime hinds a year {q(np.nanmean(v[:, 20:, 3], 1))}, heather in winter {q(np.nanmean(v[:, 20:, 4], 1))}")


tell("as they were", [np.load(f"out/few_weald/{i}.npy") for i in GOOD], np.array([np.load(f"out/rum_weald/{i}.npz")["long"] for i in GOOD]))
for name in sys.argv[1:]:
    z = [np.load(f"out/long/{name}_{i}.npz") for i in GOOD]
    tell(name, [k["few"] for k in z], np.array([k["long"] for k in z]))
