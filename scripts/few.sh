#!/usr/bin/env bash
# All small groups of docs/predictions.md 42 but the lone stag, who cannot found by definition. The second stream waits for my river herds.
set -uo pipefail
one() { python3 slot.py uv run python scripts/few.py "$@" 2>&1 | grep -v waiting; }
kinds="hind hind+calf hind+calf+yearling two-hinds hind+stag family"
for k in $kinds; do one steady "$k" 0 60; done &
(while pgrep -f "Python scripts/river_group.py" > /dev/null; do sleep 15; done; for k in $kinds; do one d6 "$k" 0 60; done) &
wait
uv run python scripts/few.py tell
