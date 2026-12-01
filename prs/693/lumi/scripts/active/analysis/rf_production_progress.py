"""Read native RF production progress on its compute node, without opening HDF5."""
from pathlib import Path
import argparse, datetime, json, re

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('emittances',type=int,nargs='+')
args=parser.parse_args()
base=Path('/flash/project_465002453/2d5-PRAB-PAPER')
request=json.loads((base/'analysis/rf-smoke-request-20261127.json').read_text())
for job in request['production']:
    e=job['emittance']
    if e not in args.emittances: continue
    run=base/('emittance-%s/outputs/prod-%s'%(e,job['job']))
    case=json.loads((run/'case.json').read_text())
    with (run/'benchmark.stat').open('rb') as f:
        header=f.read(20000).decode()
        cols=[re.search(r'name\s*=\s*([^,\s]+)',s)[1].strip('"')
              for s in re.findall(r'&column\s+(.*?)&end',header,re.S)]
        f.seek(0,2);end=f.tell();f.seek(max(0,end-8192));tail=f.read().decode()
    data=None
    for line in reversed(tail.splitlines()):
        fields=line.split()
        if len(fields)!=len(cols): continue
        try: data=dict(zip(cols,[float(s) for s in fields]));break
        except ValueError: pass
    assert data is not None
    turns=data['t']*1e-9/case['reference_period_s']
    print(json.dumps(dict(UTC=datetime.datetime.utcnow().isoformat()+'Z',emittance=e,
        job=job['job'],completed=(run/'COMPLETED').exists(),
        nominal_turns=case['nominal_turns'],tracked_turns=turns,
        physical_time_ns=data['t'],particles=int(data['numParticles']),
        sigma_E_MeV=data['dE'],mean_kinetic_energy_MeV=data['energy'],
        stderr_bytes=(run/'run.stderr').stat().st_size)),flush=True)
