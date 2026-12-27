#!/bin/sh
# Runs a command inside the limits agreed for this shared machine: 8 GB of memory and
# 4 processor threads for all such commands together, and 11 GB (0.51 of 21.5) of GPU
# memory for each. Run one GPU job at a time.
set -eu
systemctl --user start ocelia.slice
systemctl --user set-property --runtime ocelia.slice MemoryMax=8G MemorySwapMax=2G CPUQuota=400%
exec systemd-run --user --scope --quiet --slice=ocelia.slice \
	nice -n 10 env OMP_NUM_THREADS=4 TOKENIZERS_PARALLELISM=false \
	PYTORCH_ALLOC_CONF=per_process_memory_fraction:0.51 "$@"
