#!/usr/bin/env bash
# On the shared box: the fine model as truth for the second test of the 1 km form (docs/predictions.md 60), five draws, five cores
export PYTHONPATH=$PWD/src MALLOC_TRIM_THRESHOLD_=4000000000 MALLOC_MMAP_THRESHOLD_=4000000000 MALLOC_TOP_PAD_=268435456 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 JAX_PLATFORMS=cpu XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
core=20
for i in 0 3 8 22 39; do
  taskset -c $core /work/wights-env/bin/python -W ignore scripts/spread.py unseen $i seed=2000 years=100 breed=1 build=0.08 &
  core=$((core + 1))
done
wait
