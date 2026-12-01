#!/bin/bash -l
#SBATCH --job-name=pr693-rf
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=2
#SBATCH --mem=64G
#SBATCH --time=08:00:00
set -euo pipefail
base=/flash/project_465002453/2d5-PRAB-PAPER
case="emittance-${1:?emittance required}"
mode=${2:-smok}
case "$case" in emittance-50|emittance-70|emittance-90) ;; *) exit 2;; esac
case "$mode" in smok|prod) ;; *) exit 2;; esac
root="$base/$case"
executable=/flash/project_465002453/opalx-pr693/bin/opalx-production-f8ac63538915
cd "$root"
sha256sum --check SHA256SUMS
printf '%s  %s\n' cf61045331591c77b477476280790a1806159e6ebb8ead05f5f7f7af25e9ca3c "$executable" | sha256sum --check
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
unset OPALX_TEST_PASSIVE_RING_PROBES
output="$root/outputs/$mode-${SLURM_JOB_ID:?}"
mkdir "$output"
cd "$output"
readlink -f "$executable" > executable-path.txt
sha256sum "$executable" > binary.sha256
cp "$root/$case-$mode.in" benchmark.in
cp "$root/$case-$mode.json" case.json
ln -s ../../reference-path.dat reference-path.dat
mkdir input-snapshot
cp "$base/lattice.in" "$base/$case-particles.dat" "$root/reference-path.dat" "$base/analysis/$case-source-labels.npz" input-snapshot/
cp benchmark.in case.json input-snapshot/
(cd input-snapshot && sha256sum * > SHA256SUMS)
srun --ntasks=2 --gpus-per-task=1 --gpu-bind=map_gpu:0,1 \
 --gres-flags=allow-task-sharing --cpu-bind=cores \
 "$executable" --info 1 --2D5BatchSize 128 benchmark.in > run.log 2> run.stderr
date -u +%FT%TZ > COMPLETED
