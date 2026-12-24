"""The sweep of the four assumed rules, told: each arm against the body as it is, draw by draw (docs/predictions.md 64: the bodies before, weald e6bec75; 66). uv run python scripts/four_rules.py"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1] / "checks"))
from bodies import DRAWS  # noqa: E402
from rum import path  # noqa: E402

ARMS = ["lost_lean=0.2", "lost_lean=0.6", "least_lean=0.5", "least_lean=0.65", "refill=0.4", "refill=0.8", "refill_day=0.005", "refill_day=0.02", "burn=0.015", "burn=0.06", "birth_least=0.5", "birth_least=0.9",
        "milk_least=0", "milk_least=0.3", "milk_days=190", "milk_days=280"]  # fmt: skip


def read(body):
    """By draw: prime hinds alive in the worst winter; hind calves alive in the others; what milk hinds lose for a hind more per km2; hinds 1984 over 1974; yeld hinds' loss."""
    out = []
    for d in DRAWS:
        if not path(body, d).exists():
            return None
        z = np.load(path(body, d))
        n, lost, h, b = z["n"][:, 0], z["lost"][:, 0], z["hinds"], z["bred"]
        alive = np.where(n > 4, 1 - lost / np.maximum(n, 1), np.nan)
        worst = (lost[:, 1:].sum(-1) / np.maximum(n[:, 1:].sum(-1), 1)).argmax()
        ok = (b[:, 0] > 9) & (b[:, 2] > 9)
        slope = [-np.polyfit(h[:11][ok] / 25, b[ok, k] / b[ok, k - 1], 1)[0] if ok.sum() > 4 else np.nan for k in (1, 3)]
        out.append((alive[worst, 2], np.nanmedian(np.delete(alive[:, 0], worst)), slope[0], h[10] / h[0], slope[1]))
    return np.array(out)


if __name__ == "__main__":
    base = read("working")
    rng = np.random.default_rng(0)
    pick = rng.integers(len(DRAWS), size=(4000, len(DRAWS)))
    print("| arm | prime hinds, worst winter | calves, other winters | lost by mothers a hind more | hinds, ten years |\n|---|---|---|---|---|")
    print("| as it is, middle draw | " + " | ".join(f"{v:.3f}" for v in np.nanmedian(base, 0)[:4]) + " |")
    for arm in sys.argv[1:] or ARMS:
        r = read("working," + arm)
        if r is None:
            print(f"| {arm} | not all run |")
            continue
        off = (r - base)[:, :4]
        lo, hi = np.nanpercentile(np.nanmean(off[pick], 1), [2.5, 97.5], axis=0)
        print(f"| {arm} | " + " | ".join(f"{np.nanmedian(r[:, k]):.3f}, {np.nanmean(off[:, k]):+.3f} ({lo[k]:+.3f} to {hi[k]:+.3f})" for k in range(4)) + " |")
