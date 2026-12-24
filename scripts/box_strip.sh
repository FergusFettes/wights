#!/usr/bin/env bash
# On the shared box: the fine model with leaving for good, on strips of 4 by 100 km, a thread a draw (docs/predictions.md 62). scripts/box_strip.sh FIRST_CORE YEARS DRAW...
export PYTHONPATH=$PWD/src MALLOC_TRIM_THRESHOLD_=4000000000 MALLOC_MMAP_THRESHOLD_=4000000000 MALLOC_TOP_PAD_=268435456 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 JAX_PLATFORMS=cpu XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
core=$1 years=$2; shift 2
for i in "$@"; do
  taskset -c "$core" /work/wights-env/bin/python -W ignore scripts/spread.py "strip$years" "$i" long=100000 side=4000 years="$years" far=3 seed=6000 breed=1 build=0.08 &
  core=$((core + 1))
done
wait
