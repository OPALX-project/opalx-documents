#!/bin/bash
set -euo pipefail
target=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/scaling-20261204-native-timersoff/bin/opalx
target=$(readlink -f "$target")
date -u +%FT%TZ
for pid in $(pgrep -u adelmann -f 'scaling-20261204-native-timersoff/bin/opalx'); do
    test "$(readlink /proc/$pid/exe 2>/dev/null)" = "$target" || continue
    echo "PID=$pid"
    readlink "/proc/$pid/cwd"
    tr '\0' '\n' < "/proc/$pid/environ" | grep -E '^(SLURM_PROCID|SLURM_LOCALID|SLURM_STEP_GPUS|ROCR_VISIBLE_DEVICES|HIP_VISIBLE_DEVICES|CUDA_VISIBLE_DEVICES|GPU_DEVICE_ORDINAL)='
    for file in /sys/class/kfd/kfd/proc/$pid/queues/*/gpuid; do
        test ! -r "$file" || printf '%s %s\n' "$file" "$(cat "$file")"
    done
done
