#!/usr/bin/env bash
# Grow and settle standing places: scripts/arena_all.sh PLACE SEED ... (every place with every seed); what is kept already is not grown again
cd "$(dirname "$0")/.." || exit 1
place=$1; shift; rc=0
for seed in "$@"; do
  [ -e "${WIGHTS_CACHE:-$HOME/.cache/wights}/arena/$place-$seed-ground.npz" ] || "${PALIMPSEST_AT:-../palimpsest}"/.venv/bin/python -W ignore scripts/arena_ground.py "$place" "$seed" || rc=1
  scripts/arena.sh -m wights.arena "$place" "$seed" || rc=1
done
exit $rc
