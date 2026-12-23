#!/usr/bin/env bash
# The one look at the Norwegian test animals (docs/predictions.md 34). DEER_PART=build rehearses it, with the engine runs there already.
# Totals only; each script's full output is kept in out/norway/look_<part>/, not to be read for the test animals.
set -euo pipefail
export DEER_PART="${1:?build or test}"
log="out/norway/look_$DEER_PART"
mkdir -p "$log"
run() { uv run --with numba --with scipy python "$@"; }
if [ "$DEER_PART" = test ]; then
  [ ! -e out/norway/looked ] || { echo "already looked at once"; exit 1; }
  for p in 0 1 2 3 4 5 6 7; do [ -s out/norway/engine_100tripstest_$p.npz ] || python3 slot.py uv run --with numba --with scipy python scripts/norway_engine.py 100 $p 8 trips > "$log/engine_$p.txt" 2>&1; done
fi
run scripts/norway_daily.py > "$log/daily.txt"
run scripts/norway_crossings.py > "$log/crossings.txt"
run scripts/norway_width.py > "$log/width.txt"
run scripts/norway_kinds.py > "$log/kinds.txt"
[ "$DEER_PART" = build ] || date > out/norway/looked
echo "A"; run scripts/norway_compare.py 100trips
echo "B"; grep -E "^animals|willingness at 200" "$log/width.txt"
echo "C"; grep -E "trips" "$log/kinds.txt" | cut -d';' -f1
