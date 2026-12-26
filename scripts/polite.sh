#!/bin/sh
# Runs a command inside the limits agreed for this shared machine: 8 GB of memory,
# 4 processor threads, and 11 GB (0.51 of 21.5) of GPU memory.
exec systemd-run --user --scope --quiet -p MemoryMax=8G -p MemorySwapMax=2G -p CPUQuota=400% \
	nice -n 10 env OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false \
	PYTORCH_ALLOC_CONF=per_process_memory_fraction:0.51 "$@"
