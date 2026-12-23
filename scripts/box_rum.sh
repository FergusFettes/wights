#!/usr/bin/env bash
# box_rum.sh FROM TO CORES...   draws of rum_weald.py shared out one at a time, each process held to one core
set -uo pipefail
from=$1 to=$2; shift 2
export MALLOC_TRIM_THRESHOLD_=4000000000 MALLOC_MMAP_THRESHOLD_=4000000000 MALLOC_TOP_PAD_=268435456 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 JAX_PLATFORMS=cpu XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"
uv venv -q --allow-existing /work/wights-env; uv pip install -q --python /work/wights-env/bin/python -e . /work/wights-weald
work() { core=$1; shift; for i in "$@"; do taskset -c "$core" /work/wights-env/bin/python -W ignore scripts/rum_weald.py "$i" $((i + 1)) || echo "FAILED $i"; done; }
k=0; n=$#
for core in "$@"; do mine=(); for ((i = from + k; i < to; i += n)); do mine+=("$i"); done; [ ${#mine[@]} -gt 0 ] && work "$core" "${mine[@]}" & k=$((k + 1)); done; wait
