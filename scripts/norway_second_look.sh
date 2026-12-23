#!/usr/bin/env bash
# The second and last look at the Norwegian test animals, part A only, after the fault in trips was mended (docs/predictions.md 38).
# norway_second_look.sh COMMIT     the commit the engine is frozen at
set -euo pipefail
export DEER_PART=test
frozen="${1:?the commit the engine is frozen at}"
[ ! -e out/norway/looked_twice ] || { echo "already looked at twice"; exit 1; }
git diff --quiet "$frozen" -- src scripts/norway_engine.py scripts/norway_compare.py scripts/norway_daily.py || { echo "the engine is not as it was at $frozen"; exit 1; }
grep -q "^## 38" docs/predictions.md || { echo "no forecast"; exit 1; }
log=out/norway/second_look
mkdir -p "$log"
[ -z "$(ls out/norway/engine_100tripstest_*.npz 2>/dev/null)" ] || { echo "old test runs in the way"; exit 1; }
part() { python3 slot.py uv run --with numba --with scipy python scripts/norway_engine.py 100 "$1" 8 trips > "$log/engine_$1.txt" 2>&1; }
(for p in 0 2 4 6; do part $p; done) & a=$!
(for p in 1 3 5 7; do part $p; done) & b=$!
wait $a; wait $b
[ "$(ls out/norway/engine_100tripstest_*.npz | wc -l)" -eq 8 ]
date > out/norway/looked_twice
uv run --with numba --with scipy python scripts/norway_compare.py 100trips
