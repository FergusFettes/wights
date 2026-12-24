"""The browsing rule on the deer that truly stood (docs/predictions.md 87): uv run --with scipy python scripts/stood_fit.py fit | judge BOX ..."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from floor import COLS
from scipy.optimize import minimize

BOXES = ("humber", "lakes", "breckland", "rannoch")


def load(pattern):
    R = np.concatenate([np.load(f)["rows"] for f in sorted(Path("out/stood").glob(pattern))])
    z = {k: R[:, i] for i, k in enumerate(COLS)}
    return pick(z, z["seed"] != 8)


def pick(z, at):
    return {k: v[at] for k, v in z.items()}


def rule(p, z, deer=None):
    q, a, c, m = np.exp(p)
    F = z["floor"] * z["crowns"] / 1000
    return z["offer"] * -np.expm1(-q * (1 + m * F) * (z["stood"] if deer is None else deer) * (z["grass"] + a) / (z["round"] + a) / (z["offer"] + c))


def total(x, z):
    return (x * z["land"]).sum()


def arms(z):
    return sorted(set(zip(z["deer"], z["level"])))


def mean_body(z):
    """By arm, the mean of the bodies that kept half their deer or more; the deer that stood is their mean too."""
    out = []
    for d, v in arms(z):
        y = pick(z, (z["mix"] == 0.6) & (z["deer"] == d) & (z["level"] == v))
        y = pick(y, np.argsort(y["body"], kind="stable"))
        n = len(np.unique(y["body"]))
        y = {k: x.reshape(n, -1) for k, x in y.items()}
        ok = y["stood"][:, 0] >= d / 2
        out.append({k: x[ok].mean(0) for k, x in y.items()} | {"left": n - ok.sum()})
    return out


def fit(A):
    def off(p):
        v = 0.0
        for z in A:
            at, e = z["offer"] > 0.05, z["eaten"]
            s = rule(p, z)
            r, t = (s - e)[at] / z["offer"][at], e[at] / z["offer"][at]
            v += ((s - e) ** 2 * z["land"])[at].mean() / (e[at] ** 2).mean() + (r**2).mean() / (t**2).mean() + 2 * np.log(s[at].sum() / e[at].sum()) ** 2
        return v / len(A)

    start = np.log([0.6, 0.15, 10.0, 3.0])
    return min((minimize(off, start + d, method="Nelder-Mead", options=dict(maxiter=1500, xatol=1e-3, fatol=1e-6)) for d in (0, 0.5)), key=lambda r: r.fun)


def own(p, z):
    """log q of each body and mix at 5 deer, both floors together, where its herd stood; and how many did not."""
    got, gone = {}, 0
    for b in np.unique(z["body"]):
        for m in (0.6, 2.0):
            y = pick(z, (z["body"] == b) & (z["mix"] == m) & (z["deer"] == 5))
            y = pick(y, y["stood"] >= 2.5)
            if not len(y["body"]):
                gone += 1
                continue
            q = np.linspace(-5, 3, 400)
            got[b, m] = np.interp(total(y["eaten"], y), [total(rule(np.r_[x, p[1:]], y), y) for x in q], q)
    return got, gone


def judge(name, z, p, Q):
    for d, v in arms(z):
        y = pick(z, (z["deer"] == d) & (z["level"] == v))
        fine, told, held, n = [], [], 0, 0
        for b in np.unique(y["body"]):
            for m in np.unique(y["mix"]):
                x = pick(y, (y["body"] == b) & (y["mix"] == m))
                n += 1
                if x["stood"][0] < d / 2:
                    continue
                e = total(x["eaten"], x)
                lo, mid, hi = (total(rule(np.r_[np.log(q), p[1:]], x), x) for q in Q)
                fine.append(e / total(x["offer"], x))
                told.append(mid / e)
                held += lo <= e <= hi
        print(f"{name} {d:.0f} deer, floor {v:.0f}: {len(fine)} of {n} stood; fine middle {np.median(fine):.3f} ({min(fine):.3f} to {max(fine):.3f}); middle rule over fine {1 / np.median(1 / np.array(told)):.2f}; held {held} of {len(fine)}")


FROZEN = ((0.191, 21.0, 4.74), (0.547, 0.853, 1.367))  # a, c, m; q low, middle, high

if __name__ == "__main__":
    if sys.argv[1] == "fit":
        G = {"made up": load("fit_*.npz")} | {b: load(f"{b}_*.npz") for b in BOXES}
        A = {k: mean_body(z) for k, z in G.items()}
        for k, a in A.items():
            print(k, "bodies left out, by arm:", [(int(d), int(v), int(x["left"])) for (d, v), x in zip(arms(G[k]), a)], f"grass round about {a[0]['round'].mean():.2f}")
        r = fit([x for a in A.values() for x in a])
        p = r.x
        print("q, a, c, m:", np.round(np.exp(p), 3), f"off by {r.fun:.3f}")
        for out in G:
            pp = fit([x for k, a in A.items() if k != out for x in a]).x
            print(f"  {out} left out, told over fine:", [round(total(rule(pp, x), x) / total(x["eaten"], x), 2) for x in A[out]])
        each = {}
        for b in BOXES:
            got, gone = own(p, G[b])
            print(f"  {b}: q middle {np.exp(np.median(list(got.values()))):.2f}, {gone} of 36 gone")
            for k, v in got.items():
                each.setdefault(k, []).append(v)
        Q = np.exp(np.quantile([np.mean(v) for v in each.values()], [0.1, 0.5, 0.9]))
        print(f"low, middle, high of {len(each)}:", np.round(Q, 3))
        for b in BOXES:
            judge(b, G[b], p, Q)
    else:
        for b in sys.argv[2:]:
            judge(b, load(f"{b}_*.npz"), np.r_[0, np.log(FROZEN[0])], FROZEN[1])
