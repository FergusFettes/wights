#!/usr/bin/env bash
# On the shared box: deer passed to the 1 km form and back (docs/predictions.md 60, mark 4), five draws, five cores
export PYTHONPATH=$PWD/src MALLOC_TRIM_THRESHOLD_=4000000000 MALLOC_MMAP_THRESHOLD_=4000000000 MALLOC_TOP_PAD_=268435456 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 JAX_PLATFORMS=cpu XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
core=25
for i in 0 3 8 22 39; do
  { taskset -c $core /work/wights-env/bin/python -W ignore scripts/passing.py bodies $i && taskset -c $core /work/wights-env/bin/python -W ignore scripts/passing.py pairs $i tries=30; } &
  core=$((core + 1))
done
wait
