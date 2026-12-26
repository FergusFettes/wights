#!/usr/bin/env bash
# Python for the standing places: wights as it stands here, with the weald that grew their woods. scripts/arena.sh FILE ... or -m wights.arena PLACE SEED
cd "$(dirname "$0")/.." || exit 1
exec uv run --with "weald @ git+file://weald@${WEALD:-9c55802d724333d965b1f9464165d7da566a3346}" python "$@"
