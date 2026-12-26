#!/usr/bin/env bash
# Python for the standing places: wights as it stands here, with a weald that lives their woods as the one that grew them (wights.arena.SAME), its bracken mended. scripts/arena.sh FILE ... or -m wights.arena PLACE SEED
cd "$(dirname "$0")/.." || exit 1
exec uv run --with "weald @ git+file://weald@${WEALD:-bd574c8c05dbf31925fb9483845f447ff4f55030}" python "$@"
