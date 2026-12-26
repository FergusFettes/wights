"""One year's food for Rannoch's hinds, month by month: eaten against needed, by plant, and which months fail (docs/predictions.md 148).
scripts/arena.sh scripts/hind_food.py run SEED ARM ...   to out/hind-food/SEED-ARM.json; no ARM: all of them
uv run python scripts/hind_food.py tell"""

import json
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

os.environ["COVER"] = "today"
OUT = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / "hind-food"
WARM, YEARS, HELD = 1, 4, 10  # years: before the counting, counted; few, so that the ten are still there to be fed
ONE = dict(one_day=1)
# name: body over today's, ground, deer held, stags held (None: as they come)
ARMS = {
    "one day's bites": (ONE, {}, HELD, None),
    "two days' bites": ({}, {}, HELD, None),
    "few deer": (ONE, {}, 2, None),
    "few stags": (ONE, {}, HELD, 0.5),
    "heather at its worth": (ONE | dict(heath_mix=1.0), {}, HELD, None),
    "thin grass as hinds ate it": (ONE | dict(thin=3), {}, HELD, None),
    "snow": (ONE, dict(by_place=1.0, snow=1.0), HELD, None),
}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
FLOWS = ("eaten", "upkeep", "cold", "walk", "womb", "suckling", "body")


def run(seed, *names):
    from open_hill import open_hill

    from wights import hold, shoot
    from wights.arena import KINDS
    from wights.diary import DAY
    from wights.engine import BOOK
    from wights.herd import MONTH_DAYS, Herd
    from wights.start import founders

    seed = int(seed)
    a = open_hill("rannoch", seed, "low")[0]
    a.living, start, usual = False, dict(a.plants.state), a.plants.p
    OUT.mkdir(parents=True, exist_ok=True)
    for name in names or ARMS:
        t0 = time.time()
        body, ground, deer, stags = ARMS[name]
        a.plants.p = replace(usual, **ground)
        a.plants.state, a.plants.next, a.plants.pack, a.culled = dict(start), None, np.zeros(a.dry.shape), 0
        a.greet()
        a.herd = h = Herd(a.plants.land, a.plants.standing(), seed, species=a.body._replace(**body))
        founders(h, round(1.2 * deer * a.km2), seed=seed)
        food, step, last, rows, who = a.plants.food, h.step, {}, [], np.random.default_rng([seed, 148])

        def kept(month, stock, food=food, last=last):
            last["food"] = food(month, stock)
            return last["food"]

        def told(f, step=step, last=last, h=h, who=who):
            hinds = np.flatnonzero((h.a["sex"] == 0) & (h.years >= 3) & (h.years < 9))
            return step(f, tell=int(h.a["ident"][who.choice(hinds)])) if len(hinds) else step(f)

        a.plants.food, h.step = kept, told
        for y in range(WARM + YEARS):
            for m in range(12):
                if m == 10:
                    hold(h, deer)
                    if stags is not None:
                        shoot(h, stags=stags)
                n, w, stood, book = h.n, float((h.kg**0.75).sum()), h.stock.sum(0) / 1e6 / (a.dry.sum() * h.ha), h.book.copy()
                hind = (h.a["sex"] == 0) & (h.years >= 2) & (h.years < 9)
                hinds = int(hind.sum())
                o = a.month()
                if y < WARM:
                    continue
                f, d = last["food"], o.deaths
                ate = o.eaten.sum((0, 1))
                worth = (o.eaten * f.digest).sum((0, 1))
                age = d[:, 4] / 365 if len(d) else np.zeros(0)
                hind = (h.a["sex"] == 0) & (h.years >= 2) & (h.years < 9)
                day = np.nanmean(o.diary.days, 0) if o.diary else np.full(len(DAY), np.nan)
                one = dict(zip(DAY, map(float, day), strict=True))
                rows.append(dict(
                    month=m, year=y, deer=n / a.km2, hinds=hinds, died=int(((d[:, 5] == 0) & (age >= 2) & (age < 9)).sum()) if len(d) else 0,
                    stood=stood.tolist(), ate=(ate / n / MONTH_DAYS[m]).tolist(), digest=(worth / np.maximum(ate, 1e-9)).tolist(),
                    herd=dict(zip(BOOK, ((h.book - book) / 1e6 / w / MONTH_DAYS[m]).tolist(), strict=True)),
                    fat=float(h.fat_share[hind].mean()) if hind.any() else np.nan, one=one,
                ))  # fmt: skip
        a.plants.food, a.plants.p = food, usual
        (OUT / f"{seed}-{name}.json").write_text(json.dumps(dict(kinds=KINDS, rows=rows)))
        mid = [r for r in rows if r["month"] in (0, 1, 2, 3)]
        print(f"{seed} {name}: deer {rows[0]['deer']:.1f} to {rows[-1]['deer']:.1f}, hinds dying a year {sum(r['died'] / max(r['hinds'], 1) for r in rows) / YEARS:.3f}, eaten in Jan to Apr {np.mean([r['herd']['eaten'] for r in mid]):.2f} MJ for {np.mean([sum(r['herd'][k] for k in ('keep', 'cold', 'walk')) for r in mid]):.2f}, {time.time() - t0:.0f} s", flush=True)


def tell():
    for name in ARMS:
        got = [json.loads(p.read_text()) for p in sorted(OUT.glob(f"[0-9]-{name}.json"))]
        if not got:
            continue
        of = lambda m, f: np.nanmean([f(r) for g in got for r in g["rows"] if r["month"] == m], 0)  # noqa: B023, E731
        kinds = got[0]["kinds"]
        ends = [np.mean([g["rows"][i]["deer"] for g in got]) for i in (0, -1)]
        print(f"\n**{name}** ({len(got)} seeds), deer {ends[0]:.1f} to {ends[1]:.1f} per km2\n\n| | stand, kg per ha: {', '.join(kinds)} | eaten, kg a head a day | digestible | MJ per kg^0.75 a day: eaten | keep, cold, walk | womb, milk | short | hinds' fat, % | hinds of 2 to 8 dying |\n" + "|---" * 10 + "|")
        for m, month in enumerate(MONTHS):
            h = lambda k: of(m, lambda r: r["herd"][k])  # noqa: B023, E731
            need, young = h("keep") + h("cold") + h("walk"), h("womb_heat") + h("milk_heat")
            row = lambda k, d: ", ".join(f"{v:.{d}f}" for v in of(m, lambda r: r[k]))  # noqa: B023, E731
            ate, worth = of(m, lambda r: r["ate"]), of(m, lambda r: r["digest"])
            print(f"| {month} | {row('stood', 0)} | {row('ate', 2)} | {(ate * worth).sum() / ate.sum():.2f} | {h('eaten'):.2f} | {need:.2f} | {young:.2f} | {h('eaten') - need - young:+.2f} | {100 * of(m, lambda r: r['fat']):.1f} | {of(m, lambda r: r['died'] / max(r['hinds'], 1)):.3f} |")
    print("\n**One grown hind, MJ a day, one day's bites**\n\n| | kg | " + " | ".join(FLOWS) + " |\n" + "|---" * (len(FLOWS) + 2) + "|")
    got = [json.loads(p.read_text()) for p in sorted(OUT.glob("[0-9]-one day's bites.json"))]
    for m, month in enumerate(MONTHS):
        r = [x["one"] for g in got for x in g["rows"] if x["month"] == m]
        print(f"| {month} | {np.nanmean([x['kg'] for x in r]):.0f} | " + " | ".join(f"{np.nanmean([x[k] for x in r]):.1f}" for k in FLOWS) + " |")


if __name__ == "__main__":
    {"run": run, "tell": tell}[sys.argv[1]](*sys.argv[2:])
