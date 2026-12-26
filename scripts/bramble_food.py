"""Do deer live where they may eat the bramble they stand in (docs/predictions.md 131, and 134 by its worth and growth)?
scripts/arena.sh scripts/bramble_food.py wood PLACE SEED [YEARS]   closed wood, trees standing still, to out/bramble/PLACE-SEED.json
scripts/bramble_box.sh SEED ARM [YEARS]   palimpsest's Humber box, with a fifth felled, trees alive, to out/bramble/box-SEED-ARM.json
uv run python scripts/bramble_food.py tell"""

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

OUT = Path(os.environ.get("WIGHTS_OUT", Path(__file__).parents[1] / "out")) / "bramble"
ARMS = {"no bramble": (0, 0), "not eaten": (1, 0), "as twig": (1, 1), "as grass": (1, 2)}  # does it grow, Species.bramble
ENDS = {"twig 71": (0.71 / 0.48, 1), "twig third": (1, 1 / 3), "twig 71 third": (0.71 / 0.48, 1 / 3)}  # as twig, by its worth and by its growth, against weald's
ARMS |= {k: (1, 1) for k in ENDS}
SECOND = ("no bramble", "as twig", *ENDS)
HELD, WINTER = 5, (11, 0, 1, 2, 3)


def lay(arm):
    """weald's bramble at this arm's worth and growth, for whatever is built after."""
    from weald.processes import ground_layer

    lay.real = getattr(lay, "real", ground_layer.load)
    worth, grows = ENDS.get(arm, (1, 1))

    def load(name="ground4"):
        names, p, raw = lay.real(name)
        if "bramble" in names:
            k = names.index("bramble")
            p["g"][k] *= grows
            p["digest_live"][k] *= worth
        return names, p, raw

    ground_layer.load = load


class Watch:
    """The herd's October number, what became of its hinds between Octobers, and what it ate in winter."""

    def __init__(self):
        self.october, self.live, self.when, self.diet, self.before = [], [], np.zeros(12), 0.0, None

    def autumn(self, h):
        if h.n:
            age, sex, who = h.years, h.a["sex"], h.a["ident"]
            if self.before is not None:
                self.live.append([len(self.before), int(np.isin(self.before, who).sum())])
            self.october.append(h.n)
        else:
            self.october.append(0)

    def after_cull(self, h):
        age, sex, who = h.years, h.a["sex"], h.a["ident"]
        self.before = who[(sex == 0) & (age >= 2) & (age < 9)]

    def month(self, m, out):
        d = out.deaths
        if len(d):
            self.when[m] += ((d[:, 5] == 0) & (d[:, 4] >= 730) & (d[:, 4] < 9 * 365)).sum()
        if m in WINTER:
            self.diet = self.diet + out.eaten.sum((0, 1))

    def told(self):
        live = np.array(self.live).reshape(-1, 2).sum(0)
        return dict(october=self.october, prime=float(live[1] / max(live[0], 1)), when=self.when.tolist(), diet=(np.asarray(self.diet) / max(np.sum(self.diet), 1e-9)).tolist())


def wood(place, seed, years=30, *arms):
    from wights import hold
    from wights.arena import NOVEMBER, arena
    from wights.standin import Supply

    OUT.mkdir(parents=True, exist_ok=True)
    out, t0 = {}, time.time()
    for arm in arms or list(ARMS)[:4]:
        lay(arm)
        grows, taken = ARMS[arm]
        a = arena(place, "high", int(seed), wood=False, supply=Supply(bramble=float(grows)), body=dict(bramble=taken))
        h, w, stands = a.herd, Watch(), []
        hold(h, HELD)
        for y in range(int(years)):
            for m in range(12):
                if m == NOVEMBER:
                    w.autumn(h)
                    hold(h, HELD)
                    w.after_cull(h)
                if m in (0, 3, 6):
                    live = a.plants._held()[0][a.dry].mean(0)
                    stands.append([y, m, live[a.plants.k[0]] + live[a.plants.k[3]], live[a.plants.thorn] if grows else 0.0])
                w.month(m, a.month())
        out[arm] = w.told() | dict(stands=np.array(stands).tolist(), km2=a.km2)
        r = out[arm]
        print(f"{place} {seed} {arm}: October {np.round(np.array(r['october'])[::5] / a.km2, 1)} per km2, prime hinds {r['prime']:.3f}, winter diet {np.round(r['diet'], 2)}, January kg/ha grass, bramble first {np.round(stands[0][2:])}, last {np.round(stands[-3][2:])}, {time.time() - t0:.0f} s", flush=True)
        (OUT / f"{place}-{seed}.json").write_text(json.dumps(out))


def box(seed, arm, years=60):
    """palimpsest's own box, its deer offered the leaf of its floor's bramble. Their code is wrapped here and not changed."""
    sys.path.insert(0, "tools")
    import browsed
    from palimpsest import history, starts
    from palimpsest.build import build
    from palimpsest.models import deer as theirs
    from wights import bramble

    history.ROOT = OUT / "runs"  # its woods are kept with ours
    if arm == "grow":
        (history.ROOT / "starts").mkdir(parents=True, exist_ok=True)
        return browsed.main("grow", "humber", seed, "600", "stands=4", "crowns=crowded")
    grows, taken = ARMS[arm]
    theirs.BODIES["working"] |= dict(bramble=taken)
    made = theirs._pasture()

    class Pasture(made):
        def standing(self, month=0):
            s = super().standing(month)
            if not self.floor or self.floor.bramble is None:
                return s
            if not hasattr(self, "thicket"):
                self.thicket = bramble.Thicket()
            return np.concatenate([s, self.thicket.standing(self.live())[..., None]], -1)

        def live(self):
            return self.floor._cells(self.floor.state["gl_live"])[..., self.floor.bramble]

        def food(self, month, stock):
            if not self.floor or self.floor.bramble is None:
                return super().food(month, stock)
            from dataclasses import replace

            f, k, seen = self.floor, self.floor.bramble, {}
            live, dead = f._cells(f.state["gl_live"]), f._cells(f.state["gl_dead"])
            live[..., k] = left = self.thicket.bitten(live[..., k], stock[..., -1])
            f.state = f.runner.set_ground(f.state, live, dead)
            step = f._month
            f._month = lambda y, m, much: seen.setdefault("t", step(y, m, much))
            try:
                fd = super().food(month, stock[..., :-1])
            finally:
                del f._month
            grown, loss = self.thicket.month(left, f._cells(seen["t"]["growth"])[..., k], f._cells(seen["t"]["to_dead"])[..., k])
            add = lambda v, x: np.concatenate([v, np.broadcast_to(np.asarray(x, float)[..., None], (*left.shape, 1))], -1)  # noqa: E731
            on = f._cells(np.asarray(seen["t"]["live"]) + np.asarray(seen["t"]["to_dead"]))[..., k]
            dig = np.where(on > 1e-9, f._cells(np.asarray(seen["t"]["digest_live"]) * (np.asarray(seen["t"]["live"]) + np.asarray(seen["t"]["to_dead"])))[..., k] / np.maximum(on, 1e-30), 0.48)
            wide = lambda v: np.broadcast_to(v, (*left.shape, 4))  # noqa: E731
            return replace(fd, names=(*fd.names, "bramble"), growth=add(wide(fd.growth), grown), loss=add(wide(fd.loss), loss), digest=add(wide(fd.digest), dig), into=np.append(fd.into, -1),
                           gut=np.append(fd.gut, bramble.GUT), over=fd.over if np.ndim(fd.over) == 0 else add(fd.over, 1.0), bramble=4, ready=bramble.ready(month))

    theirs._pasture = lambda: Pasture
    OUT.mkdir(parents=True, exist_ok=True)
    t0, km2 = time.time(), browsed.SIDE**2 / 1e6
    lay(arm)
    base = starts.settings(f"humber-100-s{seed}-q4-crowded") | dict(seed=int(seed))
    w = build(base | dict(browsing="scottish", held=HELD, deer=round(1.3 * HELD * km2), floor="bramble" if grows else "weald"))
    browsed.fell(w)
    d, watch, stands = browsed.part(w, "deer"), Watch(), []
    cut = browsed.strips(w.grid)
    step = d.herd.step

    def month(food, tell=-1):
        m = d.herd.month % 12
        if m == 10:
            watch.after_cull(d.herd)
        out = step(food, tell)
        watch.month(m, out)
        if m == 9:
            watch.autumn(d.herd)
        return out

    d.herd.step = month
    rows = []
    for y in range(1, int(years) + 1):
        w.advance(12 * y)
        f = d.floor
        live = f._cells(f.state["gl_live"])
        for name, where in (("felled", cut), ("standing", w.grid.land & ~cut)):
            stands.append([y, name, float(live[where][:, f.grass].sum(-1).mean()), float(live[where][:, f.bramble].mean()) if grows else 0.0])
        if y % 10 == 0:
            rows.append(dict(felled=browsed.look(w, cut), standing=browsed.look(w, w.grid.land & ~cut)))
    r = watch.told() | dict(stands=stands, km2=km2, rows=rows, taxa=browsed.part(w, "trees").taxa, end=d.herd.n)
    (OUT / f"box-{seed}-{arm.replace(' ', '_')}.json").write_text(json.dumps(r))
    print(f"box {seed} {arm}: October {r['october'][::5]}, at the end {r['end']}, prime hinds {r['prime']:.3f}, winter diet {np.round(r['diet'], 2)}, New Year kg/ha grass, bramble by place first {stands[:2]}, last {stands[-2:]}, stems over 2 m felled {sum(sum(s[2:]) for s in rows[-1]['felled']['stems']) if rows else 0:.0f}, {time.time() - t0:.0f} s", flush=True)


def tell():
    files = {}
    for p in sorted(OUT.glob("*.json")):
        if p.stem.startswith("box-"):
            _, seed, arm = p.stem.split("-")
            files.setdefault("Humber box", {}).setdefault(arm.replace("_", " "), []).append(json.loads(p.read_text()))
        else:
            for arm, r in json.loads(p.read_text()).items():
                files.setdefault(p.stem.rsplit("-", 1)[0], {}).setdefault(arm, []).append(r)
    say = lambda v, d: f"{np.mean(v):.{d}f} ({np.min(v):.{d}f} to {np.max(v):.{d}f})"  # noqa: E731
    print("| place | arm | deer per km2 in October, first ten years | last ten | prime hinds through a year | dead of them a year, March to May | bramble in the winter diet | January bramble, first and last | grass, last |\n|" + "---|" * 9)
    for place, arms in files.items():
        for arm in ARMS:
            if arm in arms:
                r = arms[arm]
                oct_ = lambda part: [float(np.mean(np.array(x["october"])[part]) / x["km2"]) for x in r]  # noqa: B023
                first, last = [x["stands"][0] for x in r], [x["stands"][-3 if place != "Humber box" else -1] for x in r]
                print(f"| {place} | {arm} | {say(oct_(slice(0, 10)), 1)} | {say(oct_(slice(-10, None)), 1)} | {say([x['prime'] for x in r], 3)} | {say([(1 - x['prime']) * sum(x['when'][2:5]) / max(sum(x['when']), 1) for x in r], 3)} | {say([x['diet'][-1] if ARMS[arm][0] else 0 for x in r], 2)} | {np.mean([v[3] for v in first]):.0f}, {np.mean([v[3] for v in last]):.0f} | {np.mean([v[2] for v in last]):.0f} |")


if __name__ == "__main__":
    {"wood": wood, "box": box, "tell": tell}[sys.argv[1]](*sys.argv[2:])
