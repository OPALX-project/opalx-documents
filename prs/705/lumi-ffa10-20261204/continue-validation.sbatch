#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --job-name=pr705-validation
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=2
#SBATCH --mem=64G
#SBATCH --time=00:20:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/logs/validation-%j.log
set -euo pipefail
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false OPENBLAS_NUM_THREADS=1
export MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
root=$PWD
sha256sum --check binary.sha256
python3 check_reference_warning.py
grep -q '\[  PASSED  \] 17 tests.' tests/TestFFT2D5Algorithm-np1/run.log
for test in TestSliceGrid TestSlicePoisson; do
 mkdir -p "tests/$test-np1"
 (cd "tests/$test-np1" && srun --ntasks=1 --gpus-per-task=1 --gpu-bind=map_gpu:0 --cpu-bind=cores "$root/build/unit_tests/SpaceCharge/$test" > run.log 2>&1)
done
mkdir -p tests/TestFFT2D5Parallel-np2
(cd tests/TestFFT2D5Parallel-np2 && srun --ntasks=2 --gpus-per-task=1 --gpu-bind=map_gpu:0,1 --cpu-bind=cores "$root/build/unit_tests/SpaceCharge/TestFFT2D5Parallel" > run.log 2>&1)
python3 prepare_run.py
for ranks in 1 2; do
 mkdir -p "smoke-np$ranks"
 cp input-snapshot/reference-path.dat "smoke-np$ranks/reference-path.dat"
 sed 's/MAXSTEPS=182825/MAXSTEPS=10/' input-snapshot/benchmark.in > "smoke-np$ranks/smoke.in"
 (cd "smoke-np$ranks" && srun --ntasks="$ranks" --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores "$root/bin/opalx" --info 1 --2D5BatchSize 128 smoke.in > run.log 2>run.stderr)
done
sha256sum --check binary.sha256
# This marker covers the executable and native startup. The separately recorded
# known-unit-test-failure.json remains a failure, not a passing unit test.
date -u +%FT%TZ > BUILD_AND_SMOKE_PASS
