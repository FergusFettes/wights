#!/usr/bin/env bash
# All herds of docs/predictions.md 40, two streams. river_group.sh [PID]     PID: a job of mine to wait for first
set -uo pipefail
if [ -n "${1:-}" ]; then while kill -0 "$1" 2>/dev/null; do sleep 15; done; fi
one() { python3 slot.py uv run python scripts/river_group.py "$@" 2>&1 | grep -v waiting; }
stream() { one "$1" 0.0001 300 {0..19}; one "$1" 0.00001 300 {0..19}; one "$1" 0.000001 300 {0..9}; }
stream steady & stream d6 & wait
uv run python scripts/river_group.py tell
