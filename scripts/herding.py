"""The bench of the flock (docs/predictions.md 141).
uv run python scripts/herding.py graze | graze-slope | dog-12 | dog-65 | dog-slope-12 | dog-slope-65      tables
uv run --with matplotlib python scripts/herding_film.py      a film"""

import json
import sys
from pathlib import Path

import numpy as np

from wights.herding import RUN, Flock, Sheep

OUT = Path(__file__).parents[1] / "out/herding/second"  # the first try, of FIRST below, is in out/herding
ARMS = {"copy only": Sheep(), "copy and run": Sheep(runs=True)}
FIRST = dict(calm_draw=True, to_all=False)
SEEDS = range(8)
SETTLE, HOUR = 1800, 3600  # seconds


def hull(p):
    """m2 inside the outermost sheep."""
    p = p[np.lexsort((p[:, 1], p[:, 0]))]
    turn = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])  # noqa: E731
    side = []
    for q in (p, p[::-1]):
        h = []
        for c in q:
            while len(h) > 1 and turn(h[-2], h[-1], c) <= 0:
                h.pop()
            h.append(c)
        side += h[:-1]
    x, y = np.array(side).T
    return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


def bunchings(area, within=120):
    """Times the room taken falls to under half of what it was inside two minutes; the next is counted once it has grown by half again."""
    n, i, low = 0, within, None
    while i < len(area):
        if low is None:
            if area[i] < area[max(i - within, 0) : i].max() / 2:
                n, low = n + 1, area[i]
        else:
            low = min(low, area[i])
            if area[i] > 1.5 * low:
                low = None
                i += within
        i += 1
    return n


def flock(n, seed, sheep, pen=None, hill=0.0):
    rng = np.random.default_rng([seed, n])
    mid = np.array(pen) / 2 if pen else np.zeros(2)
    return Flock(mid + rng.standard_normal((n, 2)) * np.sqrt(n), seed, sheep, pen, hill)


def grazing(n, seed, sheep, pen=None, hill=0.0):
    f, area, wide, near = flock(n, seed, sheep, pen, hill), [], [], []
    for t in range(SETTLE + HOUR):
        f.step()
        if t >= SETTLE:
            area.append(hull(f.at))
            if t % 60 == 0:
                d = np.linalg.norm(f.at[None] - f.at[:, None], axis=-1) + np.eye(n) * 1e9
                near.append(np.median(d.min(1)))
                wide.append(f.spread())
    return dict(area=float(np.median(area)), low=float(np.percentile(area, 5)), high=float(np.percentile(area, 95)), spread=float(np.mean(wide)), near=float(np.mean(near)), bunched=bunchings(np.array(area)))


def say(v, d=0):
    return f"{np.mean(v):.{d}f} ({np.min(v):.{d}f} to {np.max(v):.{d}f})"


def graze(hill=0.0):
    out = ["| flock | ground | rule | m2 it takes, middle of an hour | 5 % and 95 % of the hour | mean m to its middle | m to the nearest | bunchings an hour |", "|" + "---|" * 8]
    for n, pen in ((14, None), (46, None), (100, (80, 80)), (100, None)):
        for arm, s in ARMS.items():
            r = [grazing(n, seed, s, pen, hill) for seed in SEEDS]
            out.append(f"| {n} | {'pen of 80 m' if pen else 'open'}{', slope 0.2' if hill else ''} | {arm} | {say([x['area'] for x in r])} | {np.mean([x['low'] for x in r]):.0f}, {np.mean([x['high'] for x in r]):.0f} | {say([x['spread'] for x in r], 1)} | {say([x['near'] for x in r], 1)} | {say([x['bunched'] for x in r], 1)} |")
            print(out[-1], flush=True)
    write("slope" if hill else "graze", out)


def driven(n, seed, sheep, hill=0.0, longest=1800):
    """A flock that has grazed for half an hour, a dog 60 m off, a gate 150 m away on the other side. Brought when the middle is within 10 m of the gate and nine in ten within twice the room a gathered flock takes."""
    f = flock(n, seed, sheep, hill=hill)
    for _ in range(SETTLE):
        f.step()
    mid, before = f.at.mean(0), f.spread()
    f.dog, goal = mid + np.array([-60.0 - 2 * before, 0]), mid + np.array([150.0, 0])
    wide, seen = [], None
    for t in range(longest):
        f.step(goal)
        wide.append(f.spread())
        if seen is None and (f.does == RUN).any() and np.linalg.norm(f.at - f.dog, axis=1).min() < f.s.sees_dog:
            seen = t
        off = np.linalg.norm(f.at - f.at.mean(0), axis=1)
        if np.linalg.norm(f.at.mean(0) - goal) < 10 and np.mean(off < 2 * f.s.near * n ** (2 / 3)) >= 0.9:
            break
    done = t < longest - 1
    after = np.array(wide[seen or 0 :])
    low = after[: 300].min()
    half = int(np.argmax(after <= (after[0] + low) / 2))
    return dict(done=done, seconds=t + 1, before=before, low=float(low), half=half, driving=float(np.median(after)))


def dog(hill=0.0, far=65.0):
    out = ["| sheep | shuns the dog from | rule | brought to the gate, of 8 | seconds, where brought | mean m to the middle before | tightest in five minutes | seconds to half of that closing | while driven |", "|" + "---|" * 9]
    for n in (5, 14, 46, 100, 200):
        for arm, s in ARMS.items():
            r = [driven(n, seed, s._replace(sees_dog=far), hill) for seed in SEEDS]
            ok = [x["seconds"] for x in r if x["done"]]
            out.append(f"| {n} | {far:.0f} m | {arm} | {len(ok)} | {say(ok) if ok else ''} | {say([x['before'] for x in r], 1)} | {say([x['low'] for x in r], 1)} | {say([x['half'] for x in r])} | {say([x['driving'] for x in r], 1)} |")
            print(out[-1], flush=True)
    write(f"{'dog-slope' if hill else 'dog'}-{far:.0f}", out)


def write(name, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.md").write_text("\n".join(rows) + "\n")
    (OUT / f"{name}.json").write_text(json.dumps(rows))


if __name__ == "__main__":
    {"graze": graze, "graze-slope": lambda: graze(0.2)}.get(sys.argv[1], lambda: dog(0.2 if "slope" in sys.argv[1] else 0.0, float(sys.argv[1].split("-")[-1])))()
