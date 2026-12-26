"""The model against the wood survey, place by place (docs/predictions.md 140): uv run --with scipy --with matplotlib python scripts/real_tell.py      out/real/table.md, places.csv and real.png"""

import csv
import json
from collections import defaultdict

import numpy as np
from real_places import COVER, OUT, SURVEY
from scipy.stats import spearmanr

BANDS = {"<100": 50, "100": 350, "600": 850, "1100": 1800, ">2500": 3500}  # stems per ha; the last two ends ours
LEAST_HA, DRAWS = 20.0, 4000
GRASS = "grass"
ARMS = {"low": ("counted", "even", "hefts", "full", "many"), "high": ("counted", "even")}  # by picks, as scripts/real_woods.py; "even" is the one judged
THIN = 0.5  # a place where more of its grass than this stands thinner than was measured is left out of that arm


def band(s):
    s = s.replace(" ", "")
    return next((v for k, v in BANDS.items() if s.startswith(k)), None)


def surveyed(woods):
    """Hectares, stems per ha of established and of visible regeneration of native kinds, share of the ground called high or very high, and share of rows with no band."""
    w = [v for v in woods if v["TYPE"] == "Native woodland" and (v["SEMINT_PCT"] or 0) >= 50 and v["HECTARES"]]
    ha = sum(v["HECTARES"] for v in w)
    if not ha:
        return None
    sums, blank, rows = defaultdict(float), 0, 0
    for v in w:
        for kind, stage, stocking, _ in v["young"]:
            if "*" not in kind:
                continue
            n = band(stocking or "")
            rows, blank = rows + 1, blank + (n is None)
            sums[stage] += v["HECTARES"] * (n or 0)
    told = [v for v in w if (v["HERBIVORE"] or "").strip()]
    return dict(ha=ha, young=sums["Established regeneration"] / ha, small=sums["Visible regeneration"] / ha, blank=blank / max(rows, 1), canopy=sum(v["HECTARES"] * (v["CANOPY_PCT"] or 0) for v in w) / ha,
                hit=sum(v["HECTARES"] for v in told if "High" in v["HERBIVORE"]) / max(sum(v["HECTARES"] for v in told), 1e-9))


def model(name, picks, arm, seed=1):
    r = json.loads((OUT / "runs" / f"{name}-{seed}-{picks}.json").read_text())
    c = r["runs"][arm]
    none = json.loads((OUT / "runs" / f"{name}-{seed}-low.json").read_text())["runs"]["none"]
    return dict(m=sum(c["rows"][-1]["young"]), none=sum(none["rows"][-1]["young"]), first=sum(c["rows"][0]["young"]), stood=c["stood"], bitten=c["bitten"], thin=c["thin"], short=c["short"])


def slope(deer, y):
    return np.polyfit(deer, np.log(y + 1), 1)[0]


def marks(rows, picks):
    g = lambda k: np.array([r[k] for r in rows], float)  # noqa: E731
    m, s, deer = g(f"m_{picks}"), g("young"), g("deer")
    rng = np.random.default_rng(1)
    draws = [rng.integers(len(rows), size=len(rows)) for _ in range(DRAWS)]
    lo, hi = np.percentile([slope(deer[i], s[i]) for i in draws], (2.5, 97.5))
    where = spearmanr(m, s).statistic
    spread = np.percentile([spearmanr(m[i], s[i]).statistic for i in draws], (2.5, 97.5))
    alone = max(spearmanr(-v, s).statistic for v in (deer, g("ewes"), deer + g("ewes")))  # the best of the counts by themselves
    hit, hit_alone = spearmanr(g(f"bitten_{picks}"), g("hit")).statistic, spearmanr(deer, g("hit")).statistic
    level, stood = np.median(m) / np.median(s), np.mean(np.abs(g(f"stood_{picks}") / deer - 1) <= 0.2)
    return [f"{len(rows)}", f"{where:.2f} ({spread[0]:.2f} to {spread[1]:.2f})", f"{alone:.2f}", f"{hit:.2f}", f"{hit_alone:.2f}", f"{slope(deer, m):.3f}", f"{slope(deer, s):.3f} ({lo:.3f} to {hi:.3f})", f"{np.median(m):.0f} / {np.median(s):.0f} = {level:.2f}", f"{stood:.2f}"], [
        where >= 0.4 and where >= alone + 0.1, hit >= 0.4, lo <= slope(deer, m) <= hi, 0.5 <= level <= 2, stood >= 0.8]


def main():
    places, found = json.loads((OUT / "places.json").read_text()), json.loads((SURVEY / "build.json").read_text())
    sheep = json.loads((OUT / "sheep.json").read_text())["places"]
    rows, few = [], 0
    for name, p in places.items():
        s = surveyed(found[name])
        if not s or s["ha"] < LEAST_HA or sheep[name]["known"] < 0.5:
            few += 1
            continue
        with np.load(COVER / f"{name}.npz") as z:
            grass = float(z[GRASS].mean()) if GRASS in z else np.nan
        r = dict(place=name, deer=p["deer"], ewes=sheep[name]["ewes"], grass=grass) | s
        for picks in ("low", "high"):
            for arm in ARMS[picks]:
                r |= {f"{k}_{picks} {arm}": v for k, v in model(name, picks, arm).items()}
        rows.append(r)
    with open(OUT / "places.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0])
        w.writeheader()
        w.writerows(rows)
    out = [f"{len(rows)} places with {LEAST_HA:.0f} ha or more of native, half semi-natural wood and their sheep told; {few} without. A row leaves out places where over half the grass stands thinner than was measured.", "",
           "| places | picks and sheep | how many | 1 where: model and survey | the best of the counts alone | 2 share bitten and high impact | the count alone | 3 log stems a deer, model | survey | 4 middle place, model / survey | 5 stood within a fifth | marks met |", "|" + "---|" * 12]
    mid = np.nanmedian([r["grass"] for r in rows])
    for label, part in (("all", rows), ("less grass", [r for r in rows if r["grass"] <= mid]), ("more grass", [r for r in rows if r["grass"] > mid])):
        for picks in (f"{p} {arm}" for p, arms in ARMS.items() for arm in arms):
            fit = [r for r in part if r[f"thin_{picks}"] <= THIN]
            if len(fit) > 4:
                said, met = marks(fit, picks)
                out.append(f"| {label} | {picks} | " + " | ".join(said) + " | " + ", ".join(str(i + 1) for i, v in enumerate(met) if v) + " |")
    (OUT / "table.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))
    draw(rows)


def draw(rows):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, soft, line = "#191919", "#666666", "#e7e7e7"
    plt.rcParams.update({"font.size": 10, "text.color": ink, "axes.labelcolor": soft, "xtick.color": soft, "ytick.color": soft, "axes.edgecolor": line})
    g = lambda k: np.array([r[k] for r in rows], float)  # noqa: E731
    f, (a, b) = plt.subplots(1, 2, figsize=(11, 4.8), facecolor="#ffffff")
    a.scatter(g("m_low even") + 1, g("young") + 1, s=36, color="#257de0", edgecolor="#ffffff", lw=1)
    top = max((g("m_low even") + 1).max(), (g("young") + 1).max()) * 1.3
    a.plot([1, top], [1, top], color=soft, lw=1)
    a.set(xscale="log", yscale="log", xlim=(0.8, top), ylim=(0.8, top), xlabel="model, young stems per ha, and one", ylabel="survey, and one")
    a.set_title("Each place; on the line both agree", loc="left", color=ink)
    for k, c, n in (("m_low even", "#257de0", "model"), ("young", "#f47230", "survey")):
        b.scatter(g("deer"), g(k) + 1, s=36, color=c, edgecolor="#ffffff", lw=1, label=n)
    b.set(yscale="log", xlabel="deer counted per km²", ylabel="young stems per ha, and one")
    b.set_title("Against the deer counted", loc="left", color=ink)
    b.legend(frameon=False)
    for x in (a, b):
        x.grid(color=line, lw=0.8)
        x.set_axisbelow(True)
        x.spines[["top", "right", "left"]].set_visible(False)
    f.suptitle("Young trees in Highland woods, model and survey", x=0.01, ha="left", color=ink)
    f.tight_layout(rect=(0, 0, 1, 0.96))
    f.savefig(OUT / "real.png", dpi=150)


if __name__ == "__main__":
    main()
