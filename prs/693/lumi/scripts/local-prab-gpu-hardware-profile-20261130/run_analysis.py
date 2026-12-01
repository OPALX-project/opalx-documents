from pathlib import Path
import subprocess,shlex
L=Path(__file__).resolve().parent;R='/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/gpu-hw-044cef873-20261130'
s=(L/'analyse_remote.py').read_text()
code='from pathlib import Path\nr=Path('+repr(R)+')\n(r/"analyse_remote.py").write_text('+repr(s)+')\nprint((r/"occupancy-state.json").read_text() if(r/"occupancy-state.json").exists()else"occupancy pending")\n'
p=subprocess.run(['ssh','-o','ControlPath=none','-o','BatchMode=yes','-o','ConnectTimeout=15','lumi','python3 -'],input=code,text=True,capture_output=True,timeout=90)
print(p.stdout[-1800:],flush=True);p.check_returncode()
script='module load cray-python/3.11.7\nexport PYTHONPATH=/flash/project_465002453/2d5-PRAB-PAPER/analysis/naff-python311-deps\nexport OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1\npython '+shlex.quote(R+'/analyse_remote.py')+'\n'
p=subprocess.run(['ssh','-o','ControlPath=none','-o','BatchMode=yes','-o','ConnectTimeout=15','lumi','bash -l'],input=script,text=True,capture_output=True,timeout=180)
(L/'analysis.log').write_text(p.stdout+'\nSTDERR\n'+p.stderr);print(p.stdout[-4800:]);print(p.stderr[-900:]);p.check_returncode()
