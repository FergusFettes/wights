#!/usr/bin/env bash
# Python for the standing places: wights as it stands here, with a weald that lives their woods as the one that grew them (wights.arena.SAME), its bracken mended. scripts/arena.sh FILE ... or -m wights.arena PLACE SEED
cd "$(dirname "$0")/.." || exit 1
exec uv run --with "weald @ git+file://weald@${WEALD:-49e35a4bf32b30dd75d2823d4f45887367a9dd25}" python "$@"
