"""Keep job-level GPU visibility; select a distinct logical GPU per rank."""
import os,sys,json
from pathlib import Path
mode=sys.argv[1];output=Path(sys.argv[2]);rank=int(os.environ['SLURM_LOCALID'])
assert rank in [0,1]
if mode=='shared':
    os.environ.pop('HIP_VISIBLE_DEVICES',None);os.environ.pop('CUDA_VISIBLE_DEVICES',None)
    os.environ['KOKKOS_DEVICE_ID']=str(rank)
else:os.environ.pop('KOKKOS_DEVICE_ID',None)
keys=['SLURM_PROCID','SLURM_LOCALID','SLURM_JOB_GPUS','SLURM_STEP_GPUS','ROCR_VISIBLE_DEVICES','HIP_VISIBLE_DEVICES','CUDA_VISIBLE_DEVICES','KOKKOS_DEVICE_ID','MPICH_GPU_SUPPORT_ENABLED','MPICH_GPU_IPC_ENABLED','MPICH_SMP_SINGLE_COPY_MODE']
data={k:os.environ.get(k)for k in keys};data['cpu_affinity']=sorted(os.sched_getaffinity(0));data['cgroup']=Path('/proc/self/cgroup').read_text();(output/('environment-rank-%d.json'%rank)).write_text(json.dumps(data,indent=2)+'\n')
os.execvpe(sys.argv[3],sys.argv[3:],os.environ)
