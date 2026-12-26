"""The same number of ewes spread evenly, in clumps that roam, or in clumps that keep to a heft: where do young trees get through? (docs/predictions.md 142)
scripts/arena.sh scripts/hefts.py run PLACE SEED [YEARS]     to out/hefts/PLACE-SEED.json, no deer
uv run python scripts/hefts.py tell"""

import json
import sys
import time

import numpy as np
import open_hill

OUT = open_hill.OUT.parent / "hefts"
EWES, GROUP = 20.0, 20  # per km2 of dry land; ewes in a group, assumed
SMALL, WIDE = 3, 16  # cells of 6.25 ha in a heft: 19 ha, the middle of the group ranges of Hewson & Wilson 1979 (11 to 24 ha), and 1 km2, where the hefts of 20 per km2 fill the hill


class Clumps:
    """Ewes per km2 of each cell, by month. size: cells a heft; within it by the live grass. roam: a new heft each month. clump: cells of a wide heft in use at a time, moved each month."""

    def __init__(self, a, where, size, roam=False, clump=None, ewes=EWES):
        self.rng, self.where, self.size, self.roam, self.clump = np.random.default_rng([a.seed, 142]), where, size, roam, clump
        self.n, self.cells = max(round(ewes * a.km2 / GROUP), 1), np.argwhere(where)
        self.km2 = a.wood.ha / 100
        self.lay()

    def lay(self):
        mid = self.cells[self.rng.choice(len(self.cells), self.n, replace=self.n > len(self.cells))]
        far = ((self.cells[None] - mid[:, None]) ** 2).sum(-1) + self.rng.random((self.n, len(self.cells))) * 0.5
        self.hefts = [self.cells[i] for i in np.argsort(far, axis=1)[:, : self.size]]

    def __call__(self, herd):
        if self.roam:
            self.lay()
        out, grass = np.zeros(self.where.shape), np.maximum(herd.standing[..., :1].sum(-1), 1e-6)
        for h in self.hefts:
            if self.clump:
                far = ((h - h[self.rng.integers(len(h))]) ** 2).sum(1)
                h = h[np.argsort(far, kind="stable")[: self.clump]]
            by = grass[h[:, 0], h[:, 1]]
            np.add.at(out, (h[:, 0], h[:, 1]), GROUP * by / by.sum() / self.km2)
        return out


def run(place, seed, years=30):
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    a, where = open_hill.open_hill(place, int(seed), "low")
    start = dict(a.wood.state), dict(a.plants.state)
    even = EWES * a.km2 / (where.sum() * a.wood.ha / 100)
    arms = {
        "none": 0,
        "even": np.where(where, even, 0.0),
        "roaming clumps": Clumps(a, where, SMALL, roam=True),
        "clumps in wide hefts": Clumps(a, where, WIDE, clump=SMALL),
        "small hefts": Clumps(a, where, SMALL),
    }
    out = dict(place=place, seed=int(seed), years=int(years), versions=a.head["versions"], arms={})
    for name, ewes in arms.items():
        r = open_hill.one(a, where, start, 0, ewes if callable(ewes) else (lambda h, e=ewes: e) if name != "none" else 0, 1.0, int(years))
        stems, _, h = a.wood.young()
        held = np.zeros(where.shape, bool)
        if name == "small hefts":
            held[tuple(np.concatenate(ewes.hefts).T)] = True
        r |= dict(past2=np.where(h >= 2.0, stems, 0).sum((-1, -2))[where].round(2).tolist(), past1=np.where(h >= 1.3, stems, 0).sum((-1, -2))[where].round(2).tolist(), heft=held[where].tolist())
        out["arms"][name] = r
        print(f"{place} {seed}, {name}: {np.mean(r['past2']):.0f} per ha past 2 m, cells under a tenth of the mean {np.mean(np.array(r['past2']) < np.mean(r['past2']) / 10):.2f}, twig {r['sheep_twig'] / 1000:.0f} t, short {r['sheep_short']:.2f}, thin {r['thin']:.2f}, {time.time() - t0:.0f} s", flush=True)
    (OUT / f"{place}-{seed}.json").write_text(json.dumps(out))


def tell():
    runs = [json.loads(p.read_text()) for p in sorted(OUT.glob("*.json"))]
    say = lambda v, d=2: f"{np.mean(v):.{d}f} ({np.min(v):.{d}f} to {np.max(v):.{d}f})"  # noqa: E731
    out = [f"{len(runs)} seeds, {runs[0]['place']}, {runs[0]['years']} years, {EWES:.0f} ewes per km2, no deer", "", "| ewes | stems per ha past 2 m | of no sheep | of evenly spread | ground with under a third of what it bears without sheep | with over nine tenths | sheep short of food |", "|" + "---|" * 7]
    for arm in runs[0]["arms"]:
        v, none, even = (np.array([r["arms"][k]["past2"] for r in runs]) for k in (arm, "none", "even"))
        part = v / np.maximum(none, 1e-9)
        out.append(f"| {arm} | {say(v.mean(1), 0)} | {say(v.mean(1) / none.mean(1))} | {say(v.mean(1) / even.mean(1))} | {say((part < 1 / 3).mean(1))} | {say((part > 0.9).mean(1))} | {say([r['arms'][arm]['sheep_short'] for r in runs])} |")
    inside = [np.array(r["arms"]["small hefts"]["heft"]) for r in runs]
    part = [np.array(r["arms"]["small hefts"]["past2"]) / np.maximum(r["arms"]["none"]["past2"], 1e-9) for r in runs]
    out += ["", f"Small hefts cover {say([i.mean() for i in inside])} of the open hill; median share left inside {say([np.median(p[i]) for p, i in zip(part, inside, strict=True)])}, outside {say([np.median(p[~i]) for p, i in zip(part, inside, strict=True)])}."]
    (OUT / "table.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    {"run": run, "tell": tell}[sys.argv[1]](*sys.argv[2:])
