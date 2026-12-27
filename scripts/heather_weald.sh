#!/usr/bin/env bash
set -uo pipefail
W="weald @ git+${WEALD_GIT:-https://github.com/FergusFettes/weald}@fdb8344"
one() { ${SLOT:-} uv run --with "$W" python -W ignore scripts/heather_weald.py "$@" 2>&1 | grep -v "waiting\|Updat"; }
(one measured 0 5 8 12 18 22 27 32 39) & (one measured 3 6 11 13 20 23 31 35; one plain 0 3 5 6 8 11 12 13 18 20 22 23 27 31 32 35 39) & wait
ls out/heather | wc -l
