#!/bin/bash -l
#SBATCH --job-name=prab-kv-70
#SBATCH --account=project_465002453
#SBATCH --partition=small-g
#SBATCH --nodes=1
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=7
#SBATCH --gpus-per-node=2
#SBATCH --mem=64G
#SBATCH --time=24:00:00
#SBATCH --chdir=/flash/project_465002453/2d5-PRAB-PAPER/emittance-70
#SBATCH --output=/flash/project_465002453/2d5-PRAB-PAPER/emittance-70/logs/%j.log
set -euo pipefail
root=/flash/project_465002453/2d5-PRAB-PAPER/emittance-70
mode=prod
executable=/flash/project_465002453/opalx-pr693/bin/opalx-production-f8ac63538915
sha256sum --check /flash/project_465002453/opalx-pr693/production-candidate.sha256
case "$mode" in
    cof) suffix=cof ;;
    prod|production) suffix=prod ;;
    zero|zero-current) suffix=zero ;;
    smok|smoke) suffix=smok ;;
    *) echo "Use cof, prod, zero or smok" >&2; exit 2 ;;
esac
stem="$(basename "$root")-$suffix"
cd "$root"
sha256sum --check SHA256SUMS
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=1 MPICH_GPU_IPC_ENABLED=0
unset OPALX_TEST_PASSIVE_RING_PROBES
output="$root/outputs/$mode-${SLURM_JOB_ID:?Submit this script with sbatch}"
mkdir "$output"
cd "$output"
readlink -f "$executable" > executable-path.txt
sha256sum "$executable" > binary.sha256
ln -s ../../reference-path.dat reference-path.dat
cp "$root/$stem.in" benchmark.in
solver_args=()
if [ "$suffix" != cof ]; then
    cp "$root/$stem.json" case.json
    solver_args+=(--2D5BatchSize 128)
fi
srun --ntasks=2 --gpus-per-task=1 --gpu-bind=map_gpu:0,1 \
    --gres-flags=allow-task-sharing --cpu-bind=cores \
    "$executable" --info 1 "${solver_args[@]}" benchmark.in > run.log 2> run.stderr
cp /flash/project_465002453/opalx-pr693/production-candidate.sha256 build-binary.sha256
printf '%s\n' f8ac635389152f906f0df022978e6a834e671ba0 > source-head.txt
date -u +%FT%TZ > COMPLETED
