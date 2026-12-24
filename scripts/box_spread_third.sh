#!/usr/bin/env bash
# On the shared box: the fine model twice on each of five new grounds, for the third test of the 1 km form (docs/predictions.md 60). Five cores, or ten with `box_spread_third.sh 10`
export PYTHONPATH=$PWD/src MALLOC_TRIM_THRESHOLD_=4000000000 MALLOC_MMAP_THRESHOLD_=4000000000 MALLOC_TOP_PAD_=268435456 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 JAX_PLATFORMS=cpu XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
work() { taskset -c $1 /work/wights-env/bin/python -W ignore scripts/spread.py $2 $3 seed=4000 luck=$4 years=100 breed=1 build=0.08; }
core=20
for i in 0 3 8 22 39; do
  if [ "${1:-5}" = 10 ]; then work $core third $i 0 & work $((core - 10)) twin $i 500000 &
  else { work $core third $i 0; work $core twin $i 500000; } & fi
  core=$((core + 1))
done
wait
