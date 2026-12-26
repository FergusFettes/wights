"""Do hinds come down in the winter, and does it save them? One air for the land, each place's own, and snow on it (docs/predictions.md 136).
scripts/arena.sh scripts/cold.py rannoch|arran SEED [YEARS]   rannoch: today's cover, trees as they stand; arran: no trees at all. To out/cold/PLACE-SEED.json
HOMES=1 before it: snow by place and two homes a deer, at both ends of how far apart (137), to out/cold/homes-PLACE-SEED.json
THAW=2 beside either: snow melts so many times as fast (144), to out/cold/thaw-...; `days SEED THAW ...`: how many days it then lies on Rannoch, no deer
uv run python scripts/cold.py tell [thaw-]"""

import json
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

os.environ["COVER"] = "today"
OUT = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / "cold"
ARMS = {"one air": (0.0, 0.0), "air by place": (1.0, 0.0), "air and snow by place": (1.0, 1.0)}
HOMES = {"snow, two homes to 1.3 km": "low", "snow, two homes to 7 km": "high"}
HELD, WARM, LAPSE = 10, int(os.environ.get("WARM", 10)), 6.5e-3  # deer per km2 each autumn; years before the counting; degrees a m, to tell warmth as height
THAW = float(os.environ.get("THAW", 1))
WINTER, SUMMER = [11, 0, 1, 2], [5, 6, 7, 8]


def ground(place, seed):
    if place == "rannoch":
        from open_hill import open_hill

        return open_hill(place, seed, "low")[0]
    from wights.arena import Arena
    from wights.standin import Supply

    a = Arena(place, seed, supply=Supply(thick=1.0))
    a.woods = np.zeros(a.dry.shape, bool)
    a.wood.state = a.wood.state | {k: a.wood.state[k] * 0 for k in ("n", "slow")}
    a.wood.ground.now["seed_in"] = a.wood.ground.now["seed_in"] * 0
    a.greet()
    a.plants.settled()
    return a


def run(place, seed, years=30):
    from wights import hold, snow
    from wights.homes import APART, TwoHomes
    from wights.herd import Herd
    from wights.start import founders

    seed, years, t0 = int(seed), int(years), time.time()
    snow.MELT *= THAW
    a = ground(place, seed)
    a.living, plants, out = False, a.plants.state, {}
    warm = a.plants.tas[..., 0]
    high = -(warm - warm[a.dry].mean()) / LAPSE  # m over the mean of the land
    two = os.environ.get("HOMES") == "1"
    for arm in HOMES if two else ARMS:
        by, lies = (1.0, 1.0) if two else ARMS[arm]
        homes = TwoHomes(APART[HOMES[arm]]) if two else None
        a.plants.p = replace(a.plants.p, by_place=by, snow=lies)
        a.plants.state, a.plants.next, a.plants.pack, a.culled = dict(plants), None, np.zeros(a.dry.shape), 0
        a.greet()
        a.herd = h = Herd(a.plants.land, a.plants.standing(), seed, species=a.body)
        founders(h, round(1.2 * HELD * a.km2), seed=seed)
        height, wood, days = np.zeros(12), np.zeros(12), np.zeros(12)
        dead, alive, octobers, before, snowy = {k: np.zeros(12) for k in ("hinds", "calves", "old")}, dict(hinds=0, calves=0, old=0), [], None, np.zeros(12)
        food = a.plants.food

        def kept(month, stock, food=food):
            kept.last = food(month, stock)
            return kept.last

        a.plants.food = kept
        for y in range(WARM + years):
            for m in range(12):
                late = y >= WARM
                if m == 10:
                    octobers.append(h.n / a.km2)
                    hold(h, HELD)
                    if late:
                        age, hind = h.years, h.a["sex"] == 0
                        for k, who in (("hinds", hind & (age >= 2) & (age < 9)), ("calves", age < 1), ("old", hind & (age >= 9))):
                            alive[k] += int(who.sum())
                o = a.month(first=(lambda homes=homes, h=h: homes.month(h)) if two else None)
                if late:
                    p = o.presence
                    height[m] += (p * high).sum()
                    wood[m] += p[a.woods].sum()
                    days[m] += p.sum()
                    s = np.asarray(kept.last.snow)
                    snowy[m] += (s[a.dry] > 1).mean() / years if s.ndim > 1 else 0
                    d = o.deaths
                    if len(d):
                        age, hind = d[:, 4] / 365, d[:, 5] == 0
                        for k, who in (("hinds", hind & (age >= 2) & (age < 9)), ("calves", age < 1), ("old", hind & (age >= 9))):
                            dead[k][m] += int(who.sum())
        a.plants.food = food
        gone = [np.hypot(homes.other[w][0] - x, homes.other[w][1] - y) for w, x, y in zip(h.a["ident"].tolist(), h.a["hx"], h.a["hy"], strict=True) if w in homes.other] if two else [0.0]
        out[arm] = dict(apart=float(np.median(gone or [0.0])), october=float(np.mean(octobers[WARM:])), height=(height / days).tolist(), wood=(wood / days).tolist(), dead={k: (v / max(alive[k], 1)).tolist() for k, v in dead.items()}, snowy=snowy.tolist())
        r = out[arm]
        part = lambda v, ms: np.mean([v[m] for m in ms])  # noqa: E731
        print(f"{place} {seed} {arm}: October {r['october']:.1f}, metres over the land's mean, winter {part(r['height'], WINTER):.0f}, summer {part(r['height'], SUMMER):.0f}; in wood {part(r['wood'], WINTER):.2f}, {part(r['wood'], SUMMER):.2f}; dead a year, hinds {sum(r['dead']['hinds']):.3f} (March {r['dead']['hinds'][2]:.3f}), calves {sum(r['dead']['calves']):.2f}; homes {r['apart']:.0f} m apart in the middle; days with snow, January {r['snowy'][0]:.2f}; {time.time() - t0:.0f} s", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{'thaw-' if THAW != 1 else ''}{'homes-' if two else ''}{place}-{seed}.json").write_text(json.dumps(out))


def days(seed, *thaws):
    """Share of days with over 1 cm lying, November to April, over the land; and its depth on those days, cm."""
    from wights import snow

    a, usual, was = ground("rannoch", int(seed)), snow.MELT, None
    a.plants.p = replace(a.plants.p, by_place=1.0, snow=1.0)
    start, nxt, stock = dict(a.plants.state), a.plants.next, a.plants.standing()
    for thaw in map(float, thaws):
        snow.MELT, a.plants.state, a.plants.next, a.plants.pack = usual * thaw, dict(start), nxt, np.zeros(a.dry.shape)
        lie, deep = [], []
        for month in range(12 * 12):
            s = np.asarray(a.plants.food(month, stock).snow)[a.dry]
            if month >= 24 and month % 12 in (10, 11, 0, 1, 2, 3):
                lie.append((s > 1).mean() * 31 / a_days(month))
                deep.append(s[s > 1].mean() if (s > 1).any() else np.nan)
        was = was or np.mean(lie)
        print(f"seed {seed}, thaw {thaw:g}: snow on {np.mean(lie):.3f} of days, {np.mean(lie) / was:.2f} of the first; {np.nanmean(deep):.0f} cm deep", flush=True)


def a_days(month):
    from wights.arena import MONTH_DAYS

    return MONTH_DAYS[month % 12]


def tell(which=""):
    say = lambda v, d: f"{np.mean(v):.{d}f} ({np.min(v):.{d}f} to {np.max(v):.{d}f})"  # noqa: E731
    part = lambda v, ms: float(np.mean([v[m] for m in ms]))  # noqa: E731
    print("| place | arm | deer per km2, October | m they stand lower in winter than in summer | in wood, winter | summer | hinds of 2 to 8 dead a year | in March | calves dead a year | January days with snow |\n|" + "---|" * 10)
    for place in ("rannoch", "arran"):
        got = [json.loads(p.read_text()) for p in sorted(OUT.glob(f"*{place}-*.json")) if p.name.startswith("thaw-") == bool(which)]
        for arm in (*ARMS, *HOMES):
            if not (r := [g[arm] for g in got if arm in g]):
                continue
            print(f"| {place} | {arm} | {say([x['october'] for x in r], 1)} | {say([part(x['height'], SUMMER) - part(x['height'], WINTER) for x in r], 0)} | {say([part(x['wood'], WINTER) for x in r], 2)} | {say([part(x['wood'], SUMMER) for x in r], 2)} | {say([sum(x['dead']['hinds']) for x in r], 3)} | {say([x['dead']['hinds'][2] for x in r], 3)} | {say([sum(x['dead']['calves']) for x in r], 2)} | {say([x['snowy'][0] for x in r], 2)} |")


if __name__ == "__main__":
    {"tell": tell, "days": days}[sys.argv[1]](*sys.argv[2:]) if sys.argv[1] in ("tell", "days") else run(*sys.argv[1:])
