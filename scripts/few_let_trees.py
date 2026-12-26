"""How few deer let trees back on the open hill without a fence: Rannoch under today's cover (docs/predictions.md 138).
scripts/arena.sh scripts/few_let_trees.py run SEED PICKS [YEARS] [DEER ...]   to out/few-let/SEED-PICKS.json; the last of the six to end makes the table and the picture
uv run python scripts/few_let_trees.py tell                                  out/few-let/table.md and few-let.png
PACE=9 (139): years from seed to 1.3 m where nothing bites, 6 unless given; to out/few-let/pace-9, and the last of 9, 12 and 18 makes out/few-let/paces.md; `paces` tells it again
STAGE=hill or lowland (143): weald's own seedlings of every kind (145), WEALD=425a46a...; to out/few-let/every/hill; at WEALD=664967d (143) birch, pine and rowan alone, to out/few-let/hill; `stages` tells both
DEATHS=0.05 beside STAGE (146): deaths a year of seedlings for each share of their pace lost, 0.1 unless given; `deaths` tells them
BITES=1 or 4 beside STAGE (146): days' worth a deer may bite in a day, 2 unless given; `bites` tells them
HIDDEN=0.3 beside STAGE (147): no seedling under so many m is found by a deer; `hidden` tells it
BRACKEN=frozen beside any (149), to out/few-let/every-bracken-frozen; `batch` tells the lot
FULL=0.45: seedlings found less below that height (153); PACED=hold|open: pine slow while small, weald's two ends (154); `mended` tells them
HOLDS=0: ground plants hold no seedling back, as in every run before 155; else to a folder ending in -holds
ENTRY=low|high|flat: single trees, entering by the seed that lands (157); LIKED=0.4: pine liked less (156); `seeded NAME ...` tells them (READ=off, on: off the mapped bog, on it), with the deer at which 1,000 stems a ha get through"""

import json
import os
import sys
import time

import numpy as np

os.environ["COVER"] = "today"
import open_hill

BASE = open_hill.OUT.parent / "few-let"
STAGE = os.environ.get("STAGE")
PACE, PACES = float(os.environ.get("PACE", 12 if STAGE == "hill" else 6)), (6, 9, 12, 18)
home = lambda pace: BASE if pace == 6 else BASE / f"pace-{pace:g}"  # noqa: E731
EVERY = BASE if os.environ.get("WEALD", "").startswith("664967d") else BASE / ("every-bracken-" + b if (b := os.environ.get("BRACKEN", "mended")) else "every")
DEATHS = os.environ.get("DEATHS")
BITES = {None: {}, "1": dict(one_day=1), "4": dict(bite=214.0)}[os.environ.get("BITES")]
PACED = os.environ.get("PACED")
OUT = EVERY / (STAGE + (f"-deaths-{DEATHS}" if DEATHS else "") + (f"-bites-{os.environ['BITES']}" if BITES else "") + (f"-hidden-{os.environ['HIDDEN']}" if "HIDDEN" in os.environ else "") + (f"-full-{os.environ['FULL']}" if "FULL" in os.environ else "") + (f"-{PACED}" if PACED else "") + ("" if os.environ.get("HOLDS", "1") == "0" or os.environ.get("ENTRY", "flat") != "flat" else "-holds") + (f"-liked-{os.environ['LIKED']}" if "LIKED" in os.environ else "") + (f"-entry-{os.environ['ENTRY']}" if "ENTRY" in os.environ else "") + (f"-bog-{os.environ['BOG']}" if "BOG" in os.environ else "")) if STAGE else home(PACE)
DEER, SEEDS, PICKS = (0, 1, 2, 3.5, 5, 7, 10), (1, 2, 3), ("low", "high")


def run(seed, picks, years=100, *deer):
    from wights import browse

    browse.SEEDLING_YEARS = PACE  # read anew at every use, by browse.effect and by the arena's seedlings
    if DEATHS:
        from weald.processes import rates

        rates.SEEDLING_DEATH = float(DEATHS)  # read when the year is first compiled
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    a, where = open_hill.open_hill("rannoch", int(seed), picks, (STAGE, PACED) if PACED else STAGE)
    a.body = a.body._replace(**BITES)
    a.wood.hidden = float(os.environ.get("HIDDEN", 0))
    a.wood.full = float(os.environ.get("FULL", 0)) or None
    a.wood.liked[a.wood.taxa.index("pine")] = float(os.environ.get("LIKED", 1))
    start, runs = (dict(a.wood.state), dict(a.plants.state)), {}
    for d in map(float, deer or DEER):
        r = runs[f"{d:g}"] = open_hill.one(a, where, start, d, 0, 0.0, int(years))
        print(f"{seed} {picks}, held at {d:g}: {sum(r['rows'][-1]['tall']) if r['rows'] else -1:.1f} per ha past 2 m, stood {r['rows'][-1]['deer'] if r['rows'] else -1:.1f}, {time.time() - t0:.0f} s", flush=True)
    part = OUT / f".{seed}-{picks}.part"
    part.write_text(json.dumps(dict(taxa=a.wood.taxa, versions=a.head["versions"], pace=PACE, stage=STAGE, lived_by=os.environ.get("WEALD"), open=int(where.sum()), runs=runs)))
    part.rename(OUT / f"{seed}-{picks}.json")
    if STAGE:
        return
    if PACE != 6:
        if all((home(y) / f"{s}-low.json").exists() for y in PACES for s in SEEDS):
            paces()
    elif all((OUT / f"{s}-{p}.json").exists() for s in SEEDS for p in PICKS):
        tell()


def paces():
    """Low picking alone: at each pace the deer at which half and a tenth come through, each seed against its own run without deer."""
    say = lambda v, n: f"{np.mean(v):.{n}f} ({np.min(v):.{n}f} to {np.max(v):.{n}f})"  # noqa: E731
    levels = [f"{d:g}" for d in DEER]
    out = ["Low picking, three seeds, mean and range; stems past 2 m per ha of open ground after 100 years.", "",
           "| years from seed to 1.3 m | no deer | " + " | ".join(f"of it at {d}" for d in levels[1:]) + " | half come through at, deer held per km2 | a tenth at |", "|" + "---|" * 10]
    for y in PACES:
        runs = [json.loads((home(y) / f"{s}-low.json").read_text())["runs"] for s in SEEDS]
        n = np.array([[sum(r[d]["rows"][-1]["tall"]) for d in levels] for r in runs])
        left = n / n[:, :1]
        at = lambda share: [np.interp(-share, -np.minimum.accumulate(v), DEER) for v in left]  # noqa: B023, E731
        out.append(f"| {y} | {say(n[:, 0], 0)} | " + " | ".join(say(v, 3) for v in left[:, 1:].T) + f" | {say(at(0.5), 1)} | {say(at(0.1), 1)} |")
    (BASE / "paces.md").write_text("\n".join(out) + "\n")
    print("\n".join(out), flush=True)


def stages():
    """Both ends of weald's seedlings: the deer at which half and a tenth come through, of all trees and of each kind that matters, each seed against its own run without deer."""
    say = lambda v, n: f"{np.mean(v):.{n}f} ({np.min(v):.{n}f} to {np.max(v):.{n}f})"  # noqa: E731
    levels = [f"{d:g}" for d in DEER]
    out = ["Three seeds, mean and range; stems past 2 m per ha of open ground after 100 years, deer held per km2 each autumn.", "",
           "| seedlings | picks | kind | no deer, 50 years | no deer | " + " | ".join(f"of it at {d}" for d in levels[1:]) + " | half come through at | a tenth at |", "|" + "---|" * 13]
    for end in ("hill", "lowland"):
        for p in PICKS:
            got = [json.loads((EVERY / end / f"{s}-{p}.json").read_text()) for s in SEEDS]
            taxa = got[0]["taxa"]
            for kind in ("all", "pine", "birch", "rowan", "willow", "aspen", "juniper", "others"):
                on = [i for i, t in enumerate(taxa) if kind == "all" or t == kind or (kind == "others" and t not in ("pine", "birch", "rowan", "willow", "aspen", "juniper"))]
                n = np.array([[[np.array(g["runs"][d]["rows"][k]["tall"])[on].sum() for d in levels] for g in got] for k in (4, -1)])
                left = n[1] / np.maximum(n[1][:, :1], 1e-9)
                at = lambda share: [np.interp(-share, -np.minimum.accumulate(v), DEER) for v in left]  # noqa: B023, E731
                out.append(f"| {end} | {p} | {kind} | {say(n[0][:, 0], 0)} | {say(n[1][:, 0], 0)} | " + " | ".join(say(v, 3) for v in left[:, 1:].T) + f" | {say(at(0.5), 1)} | {say(at(0.1), 1)} |")
    (EVERY / "stages.md").write_text("\n".join(out) + "\n")
    print("\n".join(out), flush=True)


def deaths(names=("hill-deaths-0.05", "hill-deaths-0.1", "hill-deaths-0.2"), file="deaths.md"):
    """The hill end at three rates of seedling death, or of bites, low picking: the deer at which half and a tenth come through, with and without the run at half a deer; and the deer that stood."""
    say = lambda v, n: f"{np.mean(v):.{n}f} ({np.min(v):.{n}f} to {np.max(v):.{n}f})"  # noqa: E731
    crossing = lambda x, v, share: float(np.interp(-share, -np.minimum.accumulate(v[np.argsort(x)]), np.sort(x)))  # noqa: E731
    levels, out = (0, 0.5, *DEER[1:-1]), []
    for rate in names:
        runs = [json.loads(f.read_text())["runs"] for s in SEEDS if (f := EVERY / rate / f"{s}-low.json").exists()]
        if rate == "hill-deaths-0.1":
            runs = [r | json.loads((EVERY / "hill" / f"{s}-low.json").read_text())["runs"] for r, s in zip(runs, SEEDS, strict=True)]
        n = np.array([[sum(r[f"{d:g}"]["rows"][-1]["tall"]) for d in levels] for r in runs])
        left = n / n[:, :1]
        at = lambda share, on: [np.interp(-share, -np.minimum.accumulate(v[on]), np.array(levels)[on]) for v in left]  # noqa: B023, E731
        x = np.array([[np.mean([y["deer"] for y in r[f"{d:g}"]["rows"]]) for d in levels] for r in runs])
        stood = [[crossing(a, b, share) for a, b in zip(x, left, strict=True)] for share in (0.5, 0.1)]
        every, whole = np.arange(len(levels)), np.delete(np.arange(len(levels)), 1)
        out.append(f"| {rate} | {say(n[:, 0], 0)} | " + " | ".join(say(v, 3) for v in left[:, 1:].T) + f" | {say(at(0.5, every), 2)} | {say(at(0.5, whole), 2)} | {say(at(0.1, every), 1)} | " + ", ".join(f"{v:.1f}" for v in x.mean(0)[1:]) + f" | {say(stood[0], 2)} | {say(stood[1], 1)} |")
    head = ["| run | no deer | " + " | ".join(f"of it at {d:g}" for d in levels[1:]) + " | half at | half at, without the run at 0.5 | a tenth at | stood, mean of the years | half at, by deer that stood | a tenth at, by deer that stood |", "|" + "---|" * (len(levels) + 7)]
    (EVERY / file).write_text("\n".join(head + out) + "\n")
    print("\n".join(head + out), flush=True)


def seeded(*names, enough=1000.0):
    """Stems past 2 m after the years run, and the share of no deer's, by the deer that stood; the deer at which half, a tenth and `enough` a ha get through, all kinds and each."""
    for name in names:
        got = [json.loads(f.read_text()) for f in sorted((EVERY / name).glob("[0-9]-low.json"))]
        taxa, levels = got[0]["taxa"], sorted(got[0]["runs"], key=float)
        n = np.array([[g["runs"][d]["rows"][-1][os.environ.get("READ", "tall")] for d in levels] for g in got])  # seed, deer, tree
        x = np.array([[np.mean([y["deer"] for y in g["runs"][d]["rows"]]) for d in levels] for g in got])
        say = lambda v, k=0: f"{np.mean(v):,.{k}f} ({np.min(v):,.{k}f} to {np.max(v):,.{k}f})"  # noqa: E731

        def at(v, level):  # the last number of deer at which `level` still get through, straight between runs; every seed
            out = []
            for a, b in zip(x, v, strict=True):
                b = np.minimum.accumulate(b)
                out.append(np.nan if b[0] < level(b) else float(np.interp(-level(b), -b, a)) if b[-1] < level(b) else np.inf)
            return "never" if np.isnan(out).all() else "past the last run" if np.isinf(out).all() else say(out, 1)

        top = [i for i in np.argsort(-n[:, 0].mean(0)) if n[:, 0, i].mean() >= 10][:6]
        lines = [f"\n{name}, {len(got)} seeds, after {got[0]['runs']['0']['rows'][-1]['year']} years", "| held | stood | stems past 2 m a ha | of no deer's | " + " | ".join(taxa[i] for i in top) + " |", "|" + "---|" * (4 + len(top))]
        for j, d in enumerate(levels):
            lines.append(f"| {d} | {x[:, j].mean():.1f} | {say(n[:, j].sum(-1))} | {np.mean(n[:, j].sum(-1) / n[:, 0].sum(-1)):.3f} | " + " | ".join(f"{n[:, j, i].mean():,.0f}" for i in top) + " |")
        for what, level in (("half", lambda b: b[0] / 2), ("a tenth", lambda b: b[0] / 10), (f"{enough:,.0f} a ha", lambda b: enough)):
            lines.append(f"{what} at, by deer that stood: all {at(n.sum(-1), level)}; " + "; ".join(f"{taxa[i]} {at(n[..., i], level)}" for i in top))
        (EVERY / name / "seeded.md").write_text("\n".join(lines) + "\n")
        print("\n".join(lines), flush=True)


def tell():
    got = {(s, p): json.loads((OUT / f"{s}-{p}.json").read_text()) for s in SEEDS for p in PICKS}
    taxa, levels = got[1, "low"]["taxa"], [f"{d:g}" for d in DEER]
    rows = lambda s, p, d: got[s, p]["runs"][d]["rows"]  # noqa: E731
    tall = lambda p, d, k=-1: np.array([sum(rows(s, p, d)[k]["tall"]) for s in SEEDS])  # noqa: E731
    say = lambda v, n: f"{np.mean(v):.{n}f} ({np.min(v):.{n}f} to {np.max(v):.{n}f})"  # noqa: E731
    years = [r["year"] for r in rows(1, "low", "0")]
    out = [f"Stems past 2 m per ha of open ground after {years[-1]} years, three seeds, mean and range. Grown by weald {got[1, 'low']['versions']['weald'][:7]}.", "",
           "| picks | deer held per km2 | stood | stems past 2 m | of no deer's, same seed | after 50 years | dead a year | time in wood | by kind |", "|" + "---|" * 9]
    for p in PICKS:
        for d in levels:
            r = [got[s, p]["runs"][d] for s in SEEDS]
            kinds = np.mean([rows(s, p, d)[-1]["tall"] for s in SEEDS], 0)
            top = ", ".join(f"{taxa[i]} {kinds[i]:.1f}" for i in np.argsort(-kinds)[:5] if kinds[i] >= 0.05)
            out.append(f"| {p} | {d} | {say([x['rows'][-1]['deer'] for x in r], 1)} | {say(tall(p, d), 0)} | {say(tall(p, d) / tall(p, '0'), 3)} | {say(tall(p, d, len(years) // 2 - 1), 0)} | {say([x['dead'] for x in r], 2)} | {say([x['in_wood'] for x in r], 2)} | {top} |")
    out.append("")
    for p in PICKS:
        left = np.array([np.mean(tall(p, d) / tall(p, "0")) for d in levels])
        for share, name in ((0.5, "half"), (0.1, "a tenth")):
            out.append(f"{p} picking: {name} of the trees come through at {np.interp(-share, -np.minimum.accumulate(left), DEER):.1f} deer per km2 held")
    (OUT / "table.md").write_text("\n".join(out) + "\n")
    print("\n".join(out), flush=True)
    draw(tall, levels, years)


def draw(tall, levels, years):
    try:
        import matplotlib
    except ImportError:  # weald's own run has none
        import subprocess

        env = {k: v for k, v in os.environ.items() if k not in ("VIRTUAL_ENV", "PYTHONPATH")}
        subprocess.run(["uv", "run", "python", __file__, "tell"], check=True, env=env, stdout=subprocess.DEVNULL)
        return
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, soft, line = "#191919", "#666666", "#e7e7e7"
    plt.rcParams.update({"font.size": 10, "text.color": ink, "axes.labelcolor": soft, "xtick.color": soft, "ytick.color": soft, "axes.edgecolor": line})
    f, (a, b) = plt.subplots(1, 2, figsize=(11, 4.8), facecolor="#ffffff")
    for p, c in zip(PICKS, ("#257de0", "#f47230"), strict=True):
        v = np.array([tall(p, d) for d in levels])
        a.fill_between(DEER, v.min(1), v.max(1), color=c, alpha=0.15, lw=0)
        a.plot(DEER, v.mean(1), "-o", color=c, lw=2, ms=6, label=f"{p} picking")
    a.set(xlabel="deer held per km² each autumn", ylabel="stems past 2 m per ha of open ground", ylim=(0, None))
    a.set_title(f"After {years[-1]} years", loc="left", color=ink)
    a.legend(frameon=False)
    ramp = ("#0e3d7e", "#1757ac", "#2370cd", "#257de0", "#338ced", "#519ced", "#84b9f3")
    last, top = 1e9, max(tall("low", d, -1).mean() for d in levels)
    for d, c in zip(levels, ramp, strict=True):
        v = [tall("low", d, k).mean() for k in range(len(years))]
        b.plot(years, v, color=c, lw=2)
        last = min(v[-1], last - 0.045 * top)
        b.annotate(f"{d} deer", (years[-1], v[-1]), xytext=(years[-1] * 1.02, last), va="center", color=ink, fontsize=9, annotation_clip=False)
    b.set(xlabel="years", ylim=(0, None), xlim=(years[0], years[-1]))
    b.set_title("Through the years, low picking", loc="left", color=ink)
    for x in (a, b):
        x.grid(axis="y", color=line, lw=0.8)
        x.set_axisbelow(True)
        x.spines[["top", "right", "left"]].set_visible(False)
    f.suptitle("Rannoch under today's cover: how few deer let trees back on the open hill, no fence", x=0.01, ha="left", color=ink)
    f.tight_layout(rect=(0, 0, 0.97, 0.96))
    f.savefig(OUT / "few-let.png", dpi=150)


if __name__ == "__main__":
    {"run": run, "tell": tell, "paces": paces, "stages": stages, "deaths": deaths, "bites": lambda: deaths(("hill-bites-1", "hill-deaths-0.1", "hill-bites-4"), "bites.md"), "hidden": lambda: deaths(("hill-deaths-0.1", "hill-hidden-0.3"), "hidden.md"), "seeded": seeded, "mended": lambda: deaths(tuple(x for x in ("hill", "hill-full-0.45", "hill-hold", "hill-open", "hill-full-0.45-hold", "hill-full-0.45-open", "hill-full-0.45-hold-holds", "hill-full-0.45-open-holds") if (EVERY / x).exists()), "mended.md"), "batch": lambda: deaths(("hill", "hill-deaths-0.05", "hill-deaths-0.2", "hill-bites-1", "hill-bites-4", "hill-hidden-0.3", "lowland"), "batch.md")}[sys.argv[1]](*sys.argv[2:])
