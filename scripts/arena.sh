#!/usr/bin/env bash
# Python for the standing places: wights as it stands here, with a weald that lives their woods as the one that grew them (wights.arena.SAME), its bracken mended. scripts/arena.sh FILE ... or -m wights.arena PLACE SEED
cd "$(dirname "$0")/.." || exit 1
exec uv run --with "weald @ git+${WEALD_GIT:-https://github.com/FergusFettes/weald}@${WEALD:-146bcce5d6246a70bba8b0c4fd421f53754a51cc}" python "$@"
