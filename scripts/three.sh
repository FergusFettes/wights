#!/usr/bin/env bash
# The Rum runs of docs/predictions.md 81 still wanting, one at a time, each asking slot.py for its own turn; then the tell. Safe to start again.
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
W="weald @ git+${WEALD_GIT:-https://github.com/FergusFettes/weald}@08528d6"
M=$(uv run python -c "import sys;sys.path.insert(0,'checks');import rum;print(rum.mark())")
B=(working working,frail_x=0.53 working,one_day=1 working,frail_x=0.53,one_day=1)
[ $# -gt 0 ] && B=("$@")
for d in 0 3 5 6 8 12 13 20 21 22 23 31 32 39; do for b in "${B[@]}"; do
  [ -f "out/cards/rum_${M}_${b}_${d}.npz" ] || ${SLOT:-} uv run --with "$W" python checks/rum.py "$b" "$d"
done; done
uv run python scripts/three_tell.py "${B[@]}"
