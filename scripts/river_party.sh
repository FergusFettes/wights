#!/usr/bin/env bash
# The herds of docs/predictions.md 43, two streams.
set -uo pipefail
one() { python3 slot.py uv run python scripts/river_group.py "$@" 2>&1 | grep -v waiting; }
(one steady+1 0.000003 300 {0..19}; one steady+2 0.000003 300 {0..19}) & (one d6+1 0.000003 300 {0..19}; one d6+2 0.000003 300 {0..19}) & wait
uv run python scripts/river_group.py tell | grep -A2 "0.000003"
