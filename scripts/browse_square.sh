#!/usr/bin/env bash
# the fine herds of docs/predictions.md 85, one after another in one slot
cd "$(dirname "$0")/.."
for s in 1 2; do for b in 0 3 8 22; do uv run python scripts/browse_square.py run $b $s; done; done
