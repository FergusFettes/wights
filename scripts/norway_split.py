"""Deals the 294 Norwegian red deer (Zenodo 4993117, CC0) by animal: 45 % build, 45 % test, 10 % sealed. Reads the id column and nothing else.

uv run scripts/norway_split.py     writes data/norway/split.csv. The dealing is wold.cards.deal's, so the answer is the same in both projects."""

import csv
import hashlib
from pathlib import Path

SOURCE = Path("data/raw/norway/reddeerGPSdata.txt")


def deal(names, seed: str) -> dict[str, str]:
    names = sorted(set(map(str, names)), key=lambda p: hashlib.sha256(f"{seed}|{p}".encode()).digest())
    sealed = round(0.1 * len(names))
    build = (len(names) - sealed + 1) // 2
    return {p: "build" if k < build else "sealed" if k >= len(names) - sealed else "test" for k, p in enumerate(names)}


if __name__ == "__main__":
    with open(SOURCE, encoding="latin-1", newline="") as f:
        assert next(f).startswith("id,")
        ids = {line.split(",", 1)[0].strip('"') for line in f if line.strip()}
    part = deal(ids, "norwegian red deer")
    with open("data/norway/split.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(("id", "part"))
        w.writerows(sorted(part.items()))
    print(len(ids), "animals", {k: sum(v == k for v in part.values()) for k in ("build", "test", "sealed")})
