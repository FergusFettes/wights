"""Engine against tracks, both a place in about 12 hours: uv run python scripts/norway_compare.py [CELL], after norway_daily.py and all parts of norway_engine.py"""

import sys
from pathlib import Path

import numpy as np
from norway_gaps import PART

cell = sys.argv[1] if len(sys.argv) > 1 else "100"
parts = [np.load(p) for p in sorted(Path("out/norway").glob(f"engine_{cell}{"" if PART == "build" else PART}_*.npz"))]
swims, lived = np.array([p["swims"] for p in parts]), np.array([p["lived"] for p in parts])
t = np.load(f"out/norway/daily_{PART}.npz")
mix = np.array([t["years"][t["sex"] == s].sum() for s in "fm"])
mix /= mix.sum()
rng = np.random.default_rng(0)
pick, deer = rng.integers(0, len(parts), (2000, len(parts))), rng.integers(0, len(t["sex"]), (2000, len(t["sex"])))
print(f"{len(parts)} parts, {lived.sum():.0f} engine deer-years, drowned {sum(int(p['drowned']) for p in parts)}")
for q, lo in enumerate((50, 200, 500, 1000, 2000)):
    s = swims[:, :, lo // 50:].sum(2)
    e = 1000 * s.sum(0) / lived.sum(0)
    seen = [1000 * t["n"][t["sex"] == x, q].sum() / t["years"][t["sex"] == x].sum() for x in "fm"]
    ratio = (1000 * s[pick].sum(1) / lived[pick].sum(1) @ mix) / np.maximum(1000 * t["n"][deer, q].sum(1) / t["years"][deer].sum(1), 1e-9)
    print(f"{lo} m or more: engine hinds {e[0]:.0f}, stags {e[1]:.0f}, both {e @ mix:.0f}; tracks {seen[0]:.0f}, {seen[1]:.0f}, {np.dot(seen, mix):.0f}; engine over tracks {e @ mix / np.dot(seen, mix):.2f} ({np.percentile(ratio, 5):.2f} to {np.percentile(ratio, 95):.2f})")
