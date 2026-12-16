#!/bin/bash
set -euo pipefail
scaling_local=/Users/adelmann/git/opalx-documents/prs/705/scaling-20261204
scaling_remote=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/scaling-20261204-native-timersoff
mkdir -p "$scaling_local/data"
rsync -rc -e 'ssh -o BatchMode=yes -o ConnectTimeout=15' --include='*/' --include=benchmark.h5 --include=benchmark.in --include=benchmark.stat \
 --include=case.json --include=run.log --include=run.stderr --include=timing.dat \
 --include='scaling-rank-*.csv' --include='identity-rank-*.txt' --include=wall-time.txt \
 --include=STARTED --include=COMPLETED --include=RUNS_COMPLETED --include=binary.sha256 \
 --include=source.sha256 --include=input-provenance.json --include=environment.txt \
 --include=modules.txt --include=slurm-job.txt --include=accounting.txt --include='binding-*.txt' --include=diagnostic-instrumentation.patch \
 --include=build.log --include=configure.log --include='job-*.log' --exclude='*' \
 "lumi:$scaling_remote/" "$scaling_local/data/"
