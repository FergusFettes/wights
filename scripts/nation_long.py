"""Ten thousand years of deer over Britain at 1 km, alone, from 24 put down in Kent, with a row for each thing that happened. scripts/nation_long.py NAME DRAW [years=10000] [drift=1] [seed=0]
out/nation/long_<NAME>.npz: deer by km2 every hundred years, the nation by year, and the rows (bp, east, north, kind, text, path). A stopped run goes on from its last thousand years.
A breeding group: ten hinds of two years and more, and a calf. Herds are told by squares of 20 km on one piece of land; islands under 5 km2 are not told."""

import json
import sys
import time
from pathlib import Path
from typing import NamedTuple

import numpy as np
from nation import hinds, seasons
from scipy.ndimage import label

from wights.coarse import FINE, Coarse, Sharing, load

START, SQUARE, LEAST, KENT = 10_000, 20, 5, (608.5, 1230 - 150.5)
NAMES = {(144, 839): "Skye", (449, 1192): "Yell", (460, 1209): "Unst", (99, 745): "Tiree", (81, 852): "Benbecula", (120, 758): "Coll", (155, 735): "Mull", (195, 640): "Arran", (448, 86): "Wight", (243, 380): "Anglesey", (597, 170): "Sheppey", (155, 675): "Jura", (138, 660): "Islay", (115, 930): "Lewis and Harris", (80, 830): "South Uist", (82, 868): "North Uist",
         (135, 797): "Rum", (445, 1150): "Mainland of Shetland", (333, 1012): "Mainland of Orkney", (325, 1000): "Hoy", (208, 664): "Bute", (157, 836): "Raasay"}  # fmt: skip


def rows_of(c, before, lands, herds, sizes, names, state, year, main):
    """What happened this year: firsts on islands, and herds founded and lost by square."""
    out, bp = [], START - year
    who, sex, age, x, y = c.deer
    spot = herds.map.ravel()[(y * FINE).astype(int) * herds.map.shape[1] + (x * FINE).astype(int)]  # which square of which land each deer is in
    say = lambda kind, text, i, **more: out.append(dict(bp=bp, east=round(float(x[i]) * 1000), north=round(float(1230 - y[i]) * 1000), kind=kind, text=text, **more))  # noqa: E731
    grown, calf = (sex == 0) & (age >= 2), age == 0
    n = len(sizes)
    by = [np.bincount(spot[k], minlength=len(herds.land)) for k in (slice(None), grown, calf)]
    deer, does, young = (np.bincount(herds.land, b, n).astype(int) for b in by)
    for k in np.flatnonzero((sizes >= LEAST) & (np.arange(n) != main) & (np.arange(n) > 0)):
        name = names.get(k, f"an island of {sizes[k]:.0f} km2")
        for what, now, who_ in (("deer", deer[k] > 0, None), ("hind", does[k] > 0, grown), ("group", does[k] >= 10 and young[k] > 0, grown)):
            if now and (what, k) not in state["first"]:
                i = np.flatnonzero(herds.land[spot] == k)[0] if who_ is None else np.flatnonzero((herds.land[spot] == k) & who_)[0]
                state["first"][what, k] = year
                more = {}
                if what != "group":
                    j = np.flatnonzero(before[0] == who[i])
                    if len(j) and lands[int(before[4][j[0]] * FINE), int(before[3][j[0]] * FINE)] != k:
                        more = dict(path=[[round(float(before[3][j[0]]) * 1000), round(float(1230 - before[4][j[0]]) * 1000)], [round(float(x[i]) * 1000), round(float(1230 - y[i]) * 1000)]])
                since = "" if what != "group" else f", {year - state['first']['hind', k]} years after the first hind"
                say(*{"deer": ("first deer on an island", f"{name}: first deer, a {'stag' if sex[i] else 'hind'}"), "hind": ("first hind on an island", f"{name}: first grown hind"),
                      "group": ("breeding group on an island", f"{name}: ten hinds and a calf{since}")}[what], i, **more)  # fmt: skip
        if does[k] == 0 and state["had"][k] and ("group", k) not in state["first"]:
            state["failed"].append(year)
        state["had"][k] = does[k] > 0
    # Herds by square and piece of land.
    for k in np.flatnonzero((by[1] >= 10) & (by[2] > 0)).tolist():
        if k > 0 and k not in state["held"]:
            again = k in state["lost"]
            state["held"][k] = year
            i = np.flatnonzero((spot == k) & grown)[0]
            say("herd come again" if again else "herd founded", f"ten hinds and a calf in this square of {SQUARE} km" + (f", {year - state['lost'][k]} years after the last was lost" if again else " for the first time"), i)
    for k in [k for k in state["held"] if by[1][k] == 0]:
        was = herds.map[(before[4] * FINE).astype(int), (before[3] * FINE).astype(int)]
        j = np.flatnonzero((was == k) & (before[1] == 0) & (before[2] >= 1))[-1]  # where the last hind had her home the November before
        out.append(dict(bp=bp, east=round(float(before[3][j]) * 1000), north=round(float(1230 - before[4][j]) * 1000), kind="herd lost", text=f"no grown hind left in this square of {SQUARE} km, held for {year - state['held'][k]} years"))
        state["lost"][k] = year
        del state["held"][k]
    return out


class Herds(NamedTuple):
    """Each square of SQUARE km on each piece of land of LEAST km2 or more has a number; 0 is the sea and smaller islands."""

    map: np.ndarray  # that number on the shore map
    land: np.ndarray  # by number, the piece of land


def herds_of(lands, sizes):
    v, u = (np.arange(n) // (SQUARE * FINE) for n in lands.shape)
    across = u.max() + 1
    key = np.where(sizes[lands] >= LEAST, lands.astype(np.int64) * (v.max() + 1) * across + v[:, None] * across + u, -1)
    kinds, at = np.unique(key, return_inverse=True)
    return Herds(at.reshape(lands.shape).astype(np.int32), np.maximum(kinds, 0) // ((v.max() + 1) * across))


if __name__ == "__main__":
    name, i = sys.argv[1], int(sys.argv[2])
    o = {k: float(v) for k, v in (a.split("=") for a in sys.argv[3:])}
    years, drift, seed = int(o.get("years", START)), o.get("drift", 1.0), int(o.get("seed", 0))
    rates = load(f"data/coarse/{i}.npz")
    room = np.load("out/nation/ground.npz")["cover"].astype(float) @ rates.room[:3]
    z = np.load("out/nation/shore.npz")
    dry = np.unpackbits(z["dry"], count=z["shape"].prod()).reshape(z["shape"]).astype(bool)
    lands, _ = label(dry, np.ones((3, 3)))
    sizes = np.bincount(lands.ravel()) / FINE**2
    sizes[0], main = 0, lands[int(KENT[1] * FINE), int(KENT[0] * FINE)]
    names = {lands[int((1230 - n) * FINE), int(e * FINE)]: v for (e, n), v in NAMES.items()}
    names.pop(0, None)
    names.pop(main, None)
    herds = herds_of(lands, sizes)
    out, keep = Path(f"out/nation/long_{name}.npz"), Path(f"out/nation/long_{name}_state.npz")
    rng = np.random.default_rng([seed, 61])
    c = Coarse((np.arange(24) % 4 == 3).astype(int), rng.integers(2, 9, 24), KENT[0] + rng.uniform(-1, 1, 24), KENT[1] + rng.uniform(-1, 1, 24), room, rates, seed=seed, drift=drift, sharing=Sharing(seasons("rainfall", room.shape), room.shape), dry=dry)
    state = dict(first={}, had=np.zeros(len(sizes), bool), failed=[], held={}, lost={})
    rows, frames, log = [], [], []
    if keep.exists():
        s = np.load(keep, allow_pickle=True)
        c.deer, c.past, c.year = tuple(s[k] for k in ("who", "sex", "age", "x", "y")), s["past"], int(s["year"])
        state, rows, frames, log = s["state"].item(), s["rows"].tolist(), list(s["frames"]), s["log"].tolist()
        print(f"goes on from year {c.year}", flush=True)
    t0, y0 = time.time(), c.year
    for t in range(c.year, years + 1):
        if t % 100 == 0 and len(frames) <= t // 100:
            frames.append(np.bincount(c.deer[4].astype(int) * room.shape[1] + c.deer[3].astype(int), minlength=room.size).reshape(room.shape).clip(0, 65535).astype("u2"))
        if t == years:
            break
        before = c.deer
        c.step()
        rows += rows_of(c, before, lands, herds, sizes, names, state, c.year, main)
        log.append((c.year, c.n, int((c.deer[1] == 0).sum()), *c.swam.tolist()))
        if c.year % 1000 == 0 or c.year == years:
            part = keep.with_name(keep.stem + ".part.npz")
            np.savez(part, who=c.deer[0], sex=c.deer[1], age=c.deer[2], x=c.deer[3], y=c.deer[4], past=c.past, year=c.year, state=np.array(state, object), rows=np.array(rows, object), frames=np.array(frames), log=np.array(log))
            part.replace(keep)
        if c.year % 250 == 0:
            h = hinds(c)
            print(f"year {c.year}: {c.n:,} deer, {(h >= 2).sum():,} cells with 2 hinds, {len(rows)} rows, {(time.time() - t0) / (c.year - y0):.2f} s a year", flush=True)
        if c.n == 0:
            break
    np.savez_compressed(out, frames=np.array(frames), log=np.array(log), rows=json.dumps(rows), failed=np.array(state["failed"]), land=dry.reshape(1230, FINE, 660, FINE).mean((1, 3)).astype("f4"), about=json.dumps(dict(draw=i, drift=drift, seed=seed, years=years)))
    kinds = {}
    for r in rows:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    print("rows", kinds, "failed tries of hinds on islands", len(state["failed"]))
