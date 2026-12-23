"""Time and distance between fixes of the Norwegian red deer, build animals only. uv run python scripts/norway_gaps.py

DEER_PART=test makes every norway script that reads tracks use the test animals: for the one look of norway_look.sh only."""

import csv
import os
from datetime import datetime
from pathlib import Path

import numpy as np

PART = os.environ.get("DEER_PART", "build")
assert PART in ("build", "test"), "the sealed animals stay sealed"
SOURCE = Path("data/raw/norway/reddeerGPSdata.txt")


def build():
    """{id: (seconds, east, north, region, sex)} in order of time. Lines of other animals are dropped on their id, before the rest is parsed."""
    with open("data/norway/split.csv") as f:
        mine = {r["id"] for r in csv.DictReader(f) if r["part"] == PART}
    rows, bad = {}, 0
    with open(SOURCE, encoding="latin-1", newline="") as f:
        next(f)
        for line in f:
            i, _, rest = line.partition(",")
            i = i.strip('"')
            if i not in mine:
                continue
            when, east, north, region, sex = (v.strip().strip('"') for v in rest.split(","))
            try:
                rows.setdefault(i, []).append((datetime.fromisoformat(when).timestamp(), float(east), float(north), region, sex))
            except ValueError:
                bad += 1
    out = {}
    for i, r in rows.items():
        r.sort()
        out[i] = np.array([x[0] for x in r]), np.array([x[1] for x in r]), np.array([x[2] for x in r]), r[0][3], r[0][4]
    return out, bad


if __name__ == "__main__":
    deer, bad = build()
    gap = {i: np.diff(t) / 3600 for i, (t, *_) in deer.items()}
    mid = np.array([np.median(g) for g in gap.values()])
    print(len(deer), "animals,", sum(len(t) for t, *_ in deer.values()), "fixes,", bad, "unreadable")
    print("middle gap, hours: animals", {float(h): int(n) for h, n in zip(*np.unique(mid.round(1), return_counts=True))})
    print(f"animals at 2 h or less: {(mid <= 2.05).mean():.0%}; repeated times {sum((g == 0).sum() for g in gap.values())}")
    for region in sorted({v[3] for v in deer.values()}):
        k = [i for i in deer if deer[i][3] == region]
        print(region, len(k), "animals, middle gap", np.median([np.median(gap[i]) for i in k]).round(1), "h, east", *(int(f([f(deer[i][1]) for i in k])) for f in (np.min, np.max)),
              "north", *(int(f([f(deer[i][2]) for i in k])) for f in (np.min, np.max)))
    step = np.concatenate([np.hypot(np.diff(e), np.diff(n))[(np.diff(t) > 1800) & (np.diff(t) < 5400)] for t, e, n, *_ in deer.values()])
    if step.size:
        print("steps of about an hour:", step.size, "metres at 50, 90, 99, 99.9 %", np.percentile(step, (50, 90, 99, 99.9)).round())
