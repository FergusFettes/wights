#!/usr/bin/env bash
# The picking of docs/predictions.md 81: 60 deer, ten years, all 40 draws, five at a time, each asking slot.py for its turn; then who passes. Safe to start again.
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
W="weald @ git+${WEALD_GIT:-https://github.com/FergusFettes/weald}@08528d6"
TO=out/few_weald_28d4b57_frail0.53_day1
for a in 0 5 10 15 20 25 30 35; do
  [ -f "$TO/$((a + 4)).npy" ] || ${SLOT:-} uv run --with "$W" python scripts/few_weald.py $a $((a + 5)) 0 0 0.53 1
done
uv run python scripts/few_pick.py $TO
