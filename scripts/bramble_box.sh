#!/usr/bin/env bash
# palimpsest's Humber box under this wights: scripts/bramble_box.sh SEED grow|ARM [YEARS]. PALIMPSEST is a copy of it at 13d1808.
here="$(cd "$(dirname "$0")/.." && pwd)"
cd "${PALIMPSEST:-wights-palimpsest-copy}" || exit 1
export WIGHTS_OUT="${WIGHTS_OUT:-$here/out}"
exec uv run --with "weald @ git+file://weald@7e4414a" --with-editable "$here" python "$here/scripts/bramble_food.py" box "$@"
