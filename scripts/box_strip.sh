#!/usr/bin/env bash
# On the shared box: the fine model with leaving for good, on strips of 4 by 100 km, a thread and 16 GB a draw (docs/predictions.md 62). First hinds go as far as stags, then only just past 8.7 km. scripts/box_strip.sh FIRST_CORE YEARS DRAW...
export PYTHONPATH=$PWD/src MALLOC_TRIM_THRESHOLD_=4000000000 MALLOC_MMAP_THRESHOLD_=4000000000 MALLOC_TOP_PAD_=268435456 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 JAX_PLATFORMS=cpu XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
first=$1 years=$2; shift 2
for kind in "far 1" "near 0.06"; do
  read -r name length <<< "$kind"; core=$first
  for i in "$@"; do
    taskset -c "$core" /work/wights-env/bin/python -W ignore scripts/spread.py "$name$years" "$i" long=100000 side=4000 years="$years" far=3 far_hinds="$length" seed=6000 breed=1 build=0.08 &
    core=$((core + 1))
  done
  wait
done
