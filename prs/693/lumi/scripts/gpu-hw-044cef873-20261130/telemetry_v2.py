"""Sample only the assigned GPU, identified through HIP's PCI bus address."""
from pathlib import Path
import ctypes,json,subprocess,time,sys,os
R=Path(sys.argv[1]);R.mkdir(exist_ok=True)
def read_json(args):
 p=subprocess.run(['/opt/rocm-6.3.4/bin/rocm-smi',*args,'--json'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,universal_newlines=True,timeout=10)
 if p.returncode:raise RuntimeError(p.stderr)
 s=p.stdout;return json.loads(s[s.index('{'):s.rindex('}')+1])
try:
 hip=ctypes.CDLL('/opt/rocm-6.3.4/lib/libamdhip64.so');assert hip.hipSetDevice(0)==0
 bus=ctypes.create_string_buffer(64);assert hip.hipDeviceGetPCIBusId(bus,64,0)==0
 pci=bus.value.decode().lower();devices=read_json(['--showbus']);chosen=[]
 for name,data in devices.items():
  if isinstance(data,dict)and any(str(v).lower()==pci for v in data.values()):chosen.append(name.replace('card',''))
 assert len(chosen)==1,(pci,devices)
 (R/'device-selection.json').write_text(json.dumps(dict(status='PASS',hip_device=0,pci_bus=pci,smi_device=chosen[0],environment={k:os.getenv(k)for k in ['ROCR_VISIBLE_DEVICES','HIP_VISIBLE_DEVICES','SLURM_STEP_GPUS','SLURM_JOB_GPUS']}),indent=2)+'\n')
 with(R/'telemetry.jsonl').open('w')as f:
  while not(R/'STOP').exists():
   start=time.monotonic();row=dict(timestamp_ns=int(time.time()*1e9),phase=(R/'PHASE').read_text().strip()if(R/'PHASE').exists()else'unknown',device=chosen[0],readings=read_json(['-d',chosen[0],'--showuse','--showmemuse','--showmeminfo','vram']))
   f.write(json.dumps(row)+'\n');f.flush();time.sleep(max(.1,1-(time.monotonic()-start)))
except Exception as exc:
 (R/'device-selection.json').write_text(json.dumps(dict(status='UNAVAILABLE',reason=repr(exc)),indent=2)+'\n')
