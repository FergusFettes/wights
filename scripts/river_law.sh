#!/usr/bin/env bash
# The herds of docs/predictions.md 44, two streams, yearlings with their mothers.
set -uo pipefail
one() { python3 slot.py uv run python scripts/river_group.py "$@" 2>&1 | grep -v waiting; }
stream() { one "$1+1" 0.000017 300 {0..19}; one "$1+1" 0.000006 300 {0..19}; one "$1+1" 0.0000005 300 {0..59}; }
stream steady & stream d6 & wait
uv run python scripts/river_group.py tell | grep -A2 "+1_0.000017\|+1_0.000006\|+1_0.0000005"
