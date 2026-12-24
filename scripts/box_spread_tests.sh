#!/usr/bin/env bash
# On the shared box: the fine model as truth for the 1 km form (docs/predictions.md 60), five draws, fifteen cores: home shift at half and at double, and other seeds for a hundred years
export MALLOC_TRIM_THRESHOLD_=4000000000 MALLOC_MMAP_THRESHOLD_=4000000000 MALLOC_TOP_PAD_=268435456 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 JAX_PLATFORMS=cpu XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
work() { core=$1; shift; taskset -c "$core" /work/wights-env/bin/python -W ignore scripts/spread.py "$@" breed=1 build=0.08; }
core=15
for i in 0 3 8 22 39; do
  work $core half $i drift=0.001 & work $((core + 1)) double $i drift=0.004 & work $((core + 2)) fresh $i seed=1000 years=100 &
  core=$((core + 3))
done
wait
