#!/usr/bin/env bash
# Steady weather from three starts: does crowding bring them together? Two at a time.
cd "$(dirname "$0")/.." || exit 1
xargs -P 2 -L 1 uv run python scripts/century.py > out/level.txt 2>&1 <<'R'
level500 --years 100 --start 500 --supply vary_growth=0.0 vary_cold=0.0
level5000 --years 100 --start 5000 --supply vary_growth=0.0 vary_cold=0.0
level1500 --years 100 --start 1500 --supply vary_growth=0.0 vary_cold=0.0
R
