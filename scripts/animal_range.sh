#!/usr/bin/env bash
# Each uncertain animal number at the ends of its range, 40 years from 2,000 deer. Two at a time.
cd "$(dirname "$0")/.." || exit 1
{
  echo "a_base --years 40 --start 2000"
  echo "a_base1 --years 40 --start 2000 --seed 1"
  for q in keep:0.45:0.49 keep_swing:0.25:0.43 me:15.0:16.0 gut_size:0.0:0.1 cold:0.0003:0.001 cold_small:3.0:5.0 walk:4e-6:7e-6 body_worth:0.65:0.85 \
    lean_eff:0.2:0.4 fat_eff:0.4:0.6 teeth:0.01:0.04 milk_gut:0.4:1.0 milk_fat:0.05:0.1 hunger:0.02:0.08 hunger_w:0.003:0.01 newborn:0.003:0.0074 \
    womb_end:2.6:4.2 looks:3:12 fickle:0.2:1.0 drift:0.0:0.01 range_f:800.0:1600.0 leave_m:1000.0:10000.0; do
    IFS=: read -r k lo hi <<< "$q"
    echo "a_${k}_lo --years 40 --start 2000 --set $k=$lo"
    echo "a_${k}_hi --years 40 --start 2000 --set $k=$hi"
  done
} | xargs -P 2 -L 1 uv run python scripts/century.py > out/animal_range.txt 2>&1
