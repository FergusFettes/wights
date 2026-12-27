#!/usr/bin/env bash
# docs/predictions.md 64: every arm of the sweep, nine draws, two jobs at a time. Output: out/cards
cd "$(dirname "$0")/.."
go() { ${SLOT:-} uv run --with "weald @ git+${WEALD_GIT:-https://github.com/FergusFettes/weald}@fdb8344" python -c '
import subprocess, sys
for a in sys.argv[1:]:
    subprocess.run([sys.executable, "checks/rum.py", "working" + ("," + a if a != "-" else ""), *"0 5 8 12 18 22 27 32 39".split()], check=True)' "$@"; }
go - lost_lean=0.2 lost_lean=0.6 burn=0.015 burn=0.06 milk_least=0 milk_least=0.3 milk_days=190 milk_days=280 &
go least_lean=0.5 least_lean=0.65 refill=0.4 refill=0.8 refill_day=0.005 refill_day=0.02 birth_least=0.5 birth_least=0.9 &
wait
