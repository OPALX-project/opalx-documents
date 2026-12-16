#!/bin/bash -l
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --job-name=pr705-build
#SBATCH --ntasks=4
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=4
#SBATCH --mem=100G
#SBATCH --time=01:00:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/pr705-10a229c3d-20261204/logs/build-%j.log
set -euo pipefail
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false OPENBLAS_NUM_THREADS=1
export MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
root=$PWD
module list > logs/modules-build.txt 2>&1
bash configure.sh > logs/configure.log 2>&1
cmake --build build --parallel 20 --target opalx_exe TestFFT2D5Algorithm TestFFT2D5Parallel TestReferencePath TestSliceGrid TestSlicePoisson > logs/compile.log 2>&1
exe="$root/build/src/opalx"
if test -x "$root/build/bin/opalx"; then exe="$root/build/bin/opalx"; fi
cp -p "$exe" bin/opalx
srun --ntasks=1 --gpus-per-task=1 --gpu-bind=map_gpu:0 --cpu-bind=cores bin/opalx --git-revision > logs/binary-revision.txt
grep -q 10a229c3ddd417f3ca915b74e1ff154848567a8d logs/binary-revision.txt
sha256sum bin/opalx > binary.sha256
for test in TestFFT2D5Algorithm TestReferencePath TestSliceGrid TestSlicePoisson; do
 mkdir -p "tests/$test-np1"
 binary="$root/build/unit_tests/SpaceCharge/$test"
 if test -x "$root/build/bin/$test"; then binary="$root/build/bin/$test"; fi
 (cd "tests/$test-np1" && srun --ntasks=1 --gpus-per-task=1 --gpu-bind=map_gpu:0 --cpu-bind=cores "$binary" > run.log 2>&1)
done
mkdir -p tests/TestFFT2D5Parallel-np2
binary="$root/build/unit_tests/SpaceCharge/TestFFT2D5Parallel"
if test -x "$root/build/bin/TestFFT2D5Parallel"; then binary="$root/build/bin/TestFFT2D5Parallel"; fi
(cd tests/TestFFT2D5Parallel-np2 && srun --ntasks=2 --gpus-per-task=1 --gpu-bind=map_gpu:0,1 --cpu-bind=cores "$binary" > run.log 2>&1)
python3 prepare_run.py
for ranks in 1 2; do
 mkdir -p "smoke-np$ranks"
 cp input-snapshot/reference-path.dat "smoke-np$ranks/reference-path.dat"
 sed 's/MAXSTEPS=182825/MAXSTEPS=10/' input-snapshot/benchmark.in > "smoke-np$ranks/smoke.in"
 (cd "smoke-np$ranks" && srun --ntasks="$ranks" --gpus-per-task=1 --gpu-bind=single:1 --cpu-bind=cores "$root/bin/opalx" --info 1 --2D5BatchSize 128 smoke.in > run.log 2>run.stderr)
done
sha256sum --check binary.sha256
date -u +%FT%TZ > BUILD_AND_SMOKE_PASS
