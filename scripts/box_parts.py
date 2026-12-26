"""Joins a curve run on the box, one deer number a file, into one file a seed for few_let_trees.py. uv run python scripts/box_parts.py PARTS OUT_END: PARTS/{low,high}-SEED-DEER/**/1.json to out/few-let/every-bracken-mended/hill-liked-0.4-entry-{low,high}OUT_END"""

import json
import sys
from pathlib import Path

HOME = Path(__file__).parents[1] / "out/few-let/every-bracken-mended"


def main(parts, end=""):
    for entry in ("low", "high"):
        for seed in (1, 2, 3):
            got = {}
            for p in sorted(Path(parts).glob(f"{entry}-{seed}-*/**/{seed}-low.json")):
                one = json.loads(p.read_text())
                got = {**one, "runs": got.get("runs", {}) | one["runs"]}
            got["runs"] = dict(sorted(got["runs"].items(), key=lambda kv: float(kv[0])))
            to = HOME / f"hill-liked-0.4-entry-{entry}{end}"
            to.mkdir(parents=True, exist_ok=True)
            (to / f"{seed}-low.json").write_text(json.dumps(got))
            print(entry, seed, list(got["runs"]))


main(*sys.argv[1:])
