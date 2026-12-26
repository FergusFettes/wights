"""Does bracken's slow spread starve the hill's deer? Rannoch, trees standing still, one day's bites, held at HELD (docs/predictions.md 148).
scripts/arena.sh scripts/bracken.py SEED spreads|stays|none [HELD] [YEARS]; HELD 0: no deer"""

import os
import sys

import numpy as np

os.environ["COVER"] = "today"


def main(seed, arm, held=10, years=60):
    import jax.numpy as jnp
    from open_hill import open_hill

    from wights.herd import Herd
    from wights.start import founders

    seed, held, years = int(seed), float(held), int(years)
    a = open_hill("rannoch", seed, "low")[0]
    a.living, p = False, a.plants
    b = list(p.plants.model.gl_names).index("bracken")
    p.next = None
    a.greet()
    a.herd = h = Herd(p.land, p.standing(), seed, species=a.body._replace(one_day=1))
    if held:
        founders(h, round(1.2 * held * a.km2), seed=seed)
    here = np.asarray(p.state["gl_here"])[..., b] * (arm == "stays")
    month = p._month

    def fixed(*args, **kw):
        if arm != "spreads":
            new = {k: p.state[k].at[..., b].multiply(0.0) for k in ("gl_live", "gl_dead", "gl_ref")} if arm == "none" else {}
            p.state = p.state | new | {"gl_here": p.state["gl_here"].at[..., b].set(jnp.asarray(here))}
        return month(*args, **kw)

    p._month = fixed
    food, grew, rows = p.food, [0.0], []

    def kept(m, stock):
        f = food(m, stock)
        grew[0] = grew[0] + np.asarray(f.growth)[a.dry].mean(0)
        return f

    p.food = kept
    for _ in range(years):
        grew[0] = 0.0
        for m in range(12):
            if m == 10:
                october = h.n / a.km2
            if m == 2:
                stood = h.stock.sum(0) / 1e6 / (a.dry.sum() * h.ha)
            a.month(held or None)
        on = float((np.asarray(p.state["gl_here"], float)[..., b] * p.frac).sum(-1)[a.dry].mean())
        rows.append((october, stood[0], stood[2], grew[0][0], grew[0][2], on))
    r = np.array(rows)
    print(f"{seed} {arm}, held {held:g}: by tens, " + "; ".join(f"{n} " + " ".join(f"{v:.{d}f}" for v in r[:, i].reshape(-1, 10).mean(1)) for i, (n, d) in enumerate((("deer", 1), ("March grass", 0), ("March heather", 0), ("grass grown", 0), ("heather grown", 0), ("bracken on", 2)))), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
