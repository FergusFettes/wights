#!/usr/bin/env bash
# The century, other seeds, 250 m cells, and each food number at both ends of its range. Two at a time.
cd "$(dirname "$0")/.." || exit 1
mkdir -p out
xargs -P 2 -L 1 uv run python scripts/century.py > out/range.txt 2>&1 <<'R'
century --years 100 --film
seed1 --years 60 --seed 1
seed2 --years 60 --seed 2
cells250 --years 60 --size 250
grass_low --years 50 --supply grassland=1900.0
grass_high --years 50 --supply grassland=5000.0
cover_low --years 50 --supply cover=(.05,.5,.35,.1)
cover_high --years 50 --supply cover=(.25,.4,.25,.1)
half_low --years 50 --supply half=100.0
half_high --years 50 --supply half=600.0
dead_low --years 50 --supply dead=0.16
dead_high --years 50 --supply dead=0.43
pick_low --years 50 --supply pick=-0.08
pick_high --years 50 --supply pick=0.04
heath_low --years 50 --supply heath=(350.0,650.0)
heath_high --years 50 --supply heath=(1050.0,1950.0)
R
