#!/usr/bin/env bash
# Python for the standing places: wights as it stands here, with a weald that lives their woods as the one that grew them (wights.arena.SAME), its bracken mended. scripts/arena.sh FILE ... or -m wights.arena PLACE SEED
cd "$(dirname "$0")/.." || exit 1
exec uv run --with "weald @ git+file://weald@${WEALD:-1d28e7b1a30e796d03d08b26ac670edeb022ffc2}" python "$@"
