#!/usr/bin/env bash
# The 40 draws of docs/predictions.md 45, two streams. rum_weald.sh [PID]     PID: a job of mine to wait for first
set -uo pipefail
if [ -n "${1:-}" ]; then while kill -0 "$1" 2>/dev/null; do sleep 15; done; fi
W="weald @ git+${WEALD_GIT:-https://github.com/FergusFettes/weald}@fdb8344"
part() { ${SLOT:-} uv run --with "$W" python -W ignore scripts/rum_weald.py "$@" 2>&1 | grep -v "waiting\|Updat"; }
part 1 20 & part 20 40 & wait
uv run python -W ignore scripts/rum_weald.py tell
