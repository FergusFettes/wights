#!/usr/bin/env bash
# Uncrowded deer at several settings, two at a time. Each argument is one setting: "keep=0.5 fat_eff=0.5".
cd "$(dirname "$0")/.." || exit 1
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c 'o=$( (echo "=== {}"; uv run python scripts/who_dies.py ${HERD:-300 10 3} {} | grep -v "by month"; uv run python scripts/alone.py {} | tail -8) ); echo "$o"'
