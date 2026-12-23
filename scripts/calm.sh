#!/usr/bin/env bash
# All pastures of docs/predictions.md 39, one at a time. calm.sh [PID]     PID: a job of mine to pause meanwhile
set -euo pipefail
if [ -n "${1:-}" ]; then kill -STOP "$1"; trap 'kill -CONT "$1"' EXIT; fi
one() { python3 slot.py uv run python scripts/calm.py "$@"; }
for k in d36-10 d30-10 d6-10 d26-10 base-10 patch-10; do one "$k" 0 1 2; done
one base-5 1 2
one base-14 0 1 2
uv run python scripts/calm.py tell
