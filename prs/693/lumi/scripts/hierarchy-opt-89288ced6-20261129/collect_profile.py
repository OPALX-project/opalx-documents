#!/usr/bin/env python3
"""Collect small native profile evidence, leaving particle datasets on LUMI."""
from pathlib import Path
import hashlib,io,json,sys,tarfile
ROOT=Path(__file__).resolve().parent
sha=lambda data:hashlib.sha256(data).hexdigest()
out=ROOT/'analysis/results/geometry-profile'
assert json.loads((out/'profile-summary.json').read_text())['status']=='PASS'
assert json.loads((out/'comparison-summary.json').read_text())['status']=='PASS'
assert json.loads((ROOT/'smoke-validation.json').read_text())['status']=='PASS'
files=set(p for p in out.rglob('*')if p.is_file())
files.update(p for p in (ROOT/'analysis/results/smok').rglob('*')if p.is_file())
for name in ['profile-state.json','build-validation.json','source-provenance.json',
             'baseline-request.json','smoke-validation.json','smoke-timing.csv',
             'inputs.sha256','source-files.sha256','workflow.sha256',
             'dependency-provenance.json','local-test-results.json',
             'analyse_profile.py','compare_profiles.py','submit_profiles.py','analysis.sbatch','run.sbatch']:
    p=ROOT/name;assert p.is_file(),name;files.add(p)
for name in ['src/SpaceCharge/FFT2D5/FFT2D5Algorithm.cpp',
             'src/SpaceCharge/FFT2D5/FFT2D5Algorithm.h',
             'unit_tests/SpaceCharge/TestFFT2D5Algorithm.cpp',
             'unit_tests/SpaceCharge/README.md']:
    files.add(ROOT/'src'/name)
files.update(p for p in (ROOT/'build-validation').rglob('run.log')if p.is_file())
state=json.loads((ROOT/'profile-state.json').read_text())
files.update(p for p in (ROOT/'logs').glob('analysis-%s.log'%state['gates']['analysis'])if p.is_file())
manifest={str(p.relative_to(ROOT)):sha(p.read_bytes())for p in sorted(files)}
previous=ROOT.parent/'geometry-89288ced6-20261129/smoke-validation.json'
previous_data=previous.read_bytes();manifest['reference-smoke-validation.json']=sha(previous_data)
comparison=json.loads((out/'comparison-summary.json').read_text())
raw=[]
for case in comparison['timing']:
    for label,base,job in [('optimised',ROOT,case['job']),
                           ('baseline',ROOT.parent/'geometry-89288ced6-20261129',case['baseline_job'])]:
        run=base/('emittance-%s/outputs/smok-%s'%(case['emittance'],job))
        for name in ['benchmark.h5','benchmark.stat','timing.dat']:
            p=run/name
            raw.append(dict(build=label,emittance=case['emittance'],job=job,path=str(p),
                            bytes=p.stat().st_size,sha256=sha(p.read_bytes())))
raw_data=(json.dumps(raw,indent=2)+'\n').encode()
manifest['raw-data-sha256.json']=sha(raw_data)
archive=Path(sys.argv[1])
with tarfile.open(str(archive),'w:gz')as tar:
    for p in sorted(files):
        assert p.stat().st_size<30_000_000,str(p)
        tar.add(str(p),arcname=str(p.relative_to(ROOT)),recursive=False)
    for name,data in [('reference-smoke-validation.json',previous_data),
                      ('raw-data-sha256.json',raw_data),
                      ('evidence-sha256.json',(json.dumps(manifest,indent=2)+'\n').encode())]:
        item=tarfile.TarInfo(name);item.size=len(data);tar.addfile(item,io.BytesIO(data))
print(json.dumps(dict(files=len(manifest),bytes=archive.stat().st_size,sha256=sha(archive.read_bytes()))))
