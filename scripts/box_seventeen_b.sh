#!/usr/bin/env bash
# On the shared box: the 17 draws that breed like red deer, ten cores, the second ten. box_seventeen.sh SCRIPT NAME [field=value ...]
export MALLOC_TRIM_THRESHOLD_=4000000000 MALLOC_MMAP_THRESHOLD_=4000000000 MALLOC_TOP_PAD_=268435456 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 JAX_PLATFORMS=cpu XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
script=$1 name=$2; shift 2
change=("$@")
work() { core=$1; shift; taskset -c "$core" /work/wights-env/bin/python -W ignore "scripts/$script" "$name" "$@" "${change[@]}"; }
work 20 0 32 & work 21 3 35 & work 22 5 39 & work 23 6 27 & work 24 8 31 & work 25 11 23 & work 26 12 22 & work 27 13 & work 28 18 & work 29 20 & wait
