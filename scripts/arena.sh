#!/usr/bin/env bash
# Python for the standing places: wights as it stands here, with the weald that grew their woods. scripts/arena.sh FILE ... or -m wights.arena PLACE SEED
cd "$(dirname "$0")/.." || exit 1
exec uv run --with "weald @ git+file://weald@4bd8eb659937ffa8611f7324604850236f7efb6b" python "$@"
