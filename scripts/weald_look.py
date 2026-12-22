"""What weald's ground layer grows on open ground, before any deer. Run with: uv run --with weald-wights python scripts/weald_look.py"""
import numpy as np
from weald.bench.common import runner
from weald.ground.synthetic import SyntheticGround

np.set_printoptions(precision=0, suppress=True, linewidth=200)
SITES = [dict(t_mean=7.0, precip=p, soil_depth=d) for p, d in ((1200.0, 1.0), (1800.0, 0.5), (1800.0, 0.2))]
for base in (0.1, 0.5, 0.9):
    g = SyntheticGround.sites(SITES, patches=1)
    n = [c.name for c in g.classes]
    g.site_fraction[...] = 1 / len(n)
    g.class_overrides = {"base_status": np.full(g.site_fraction.shape, base)}
    run = runner("bins", g, seed_rain=0.0, ground_layer="simple")
    st, _, _ = run.run(range(8), seed=1)
    t = run.ground_table(st)
    if base == 0.1:
        print("classes", n, "kinds", t["kinds"], "floor", t["floor"][0, 0])
    for i, s in enumerate(SITES):
        for c, name in enumerate(n):
            if name == "water":
                continue
            print(f"base {base} rain {s['precip']:.0f} depth {s['soil_depth']} {name:9s} | growth a year {t['growth'][i,0,c].sum(-1)} | live end Oct {t['live'][i,0,c,:,9]} end Mar {t['live'][i,0,c,:,2]}")
