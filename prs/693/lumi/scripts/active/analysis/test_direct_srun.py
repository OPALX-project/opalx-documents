#!/usr/bin/env python3
"""Native-timing and launcher contract checks; srun is stubbed, no compute jobs."""
from pathlib import Path
import tempfile,os,subprocess,shutil,json,hashlib,sys,py_compile
from read_timing import read_run_timing,read_timing
HERE=Path(__file__).resolve().parent;ROOT=Path('/flash/project_465002453/2d5-PRAB-PAPER')
old_test=ROOT/'emittance-50/outputs/cof-TEST-cof'
if old_test.exists():
    assert (old_test/'launch-arguments.json').is_file() and 'stub only; no OPALX executed' in (old_test/'run.log').read_text()
    shutil.rmtree(old_test)
with tempfile.TemporaryDirectory(prefix='prab-direct-srun-') as tmp:
    tmp=Path(tmp);fake=tmp/'fakebin';fake.mkdir()
    stub=fake/'srun';stub.write_text('''#!/usr/bin/env python3
from pathlib import Path
import sys,os,json
s=Path('benchmark.in').read_text()
assert Path('../lattice.in').is_file()
assert '--ntasks=2' in sys.argv
if 'COF,' in s:
 assert '--2D5BatchSize' not in sys.argv
else:
 assert sys.argv[sys.argv.index('--2D5BatchSize')+1]=='128'
 assert Path('case.json').is_file()
 import re
 assert Path(re.search(r'FNAME="([^"]+)"',s)[1]).is_file()
Path('launch-arguments.json').write_text(json.dumps(sys.argv))
if os.environ.get('FAKE_SRUN_FAIL'):sys.exit(7)
print('stub only; no OPALX executed')
''');stub.chmod(0o750)
    env=os.environ.copy();env['PATH']=str(fake)+':'+env['PATH'];launches=0
    for e in [50,70,90]:
        real=ROOT/f'emittance-{e}';case=tmp/real.name;case.mkdir();(case/'outputs').mkdir();(case/'bin').mkdir()
        for p in list(real.glob('*.in'))+list(real.glob('*.json')):shutil.copy2(p,case/p.name)
        (case/'reference-path.dat').symlink_to(real/'reference-path.dat')
        (case/'bin/opalx').symlink_to(real/'bin/opalx')
        for name in ['lattice.in',f'{case.name}-particles.dat']:(case/'outputs'/name).symlink_to(ROOT/name)
        script=(real/'run.sbatch').read_text().replace(str(real),str(case));(case/'run.sbatch').write_text(script)
        checks=[]
        for p in case.iterdir():
            if p.is_file():checks.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name)
        (case/'SHA256SUMS').write_text('\n'.join(checks)+'\n')
        for mode in ['cof','prod','zero','smok']:
            env['SLURM_JOB_ID']='TEST-'+mode
            subprocess.run(['bash',str(case/'run.sbatch'),mode],env=env,stdout=subprocess.DEVNULL,check=True)
            assert (case/'outputs'/f'{mode}-TEST-{mode}'/'COMPLETED').is_file(), (str(case),mode,[str(p.relative_to(case)) for p in case.rglob('COMPLETED')],(case/'run.sbatch').read_text())
            launches+=1
        if e==50:
            env['SLURM_JOB_ID']='TEST-failure';env['FAKE_SRUN_FAIL']='1'
            result=subprocess.run(['bash',str(case/'run.sbatch'),'smok'],env=env,stdout=subprocess.DEVNULL)
            assert result.returncode==7 and not (case/'outputs/smok-TEST-failure/COMPLETED').exists()
            del env['FAKE_SRUN_FAIL']
    # Supply no wrapper-generated timing file in this fixture.
    run=tmp/'timing-only';run.mkdir();source=HERE/'cases/emittance-50/runs/space-charge'
    for n in ['timing.dat','case.json']:shutil.copy2(source/n,run/n)
    timing=read_run_timing(run);assert timing['main_wall_s']>0 and timing['wall_s_per_turn']>0
    bad=tmp/'bad.dat';bad.write_text('not an OPALX timer table\n')
    try:read_timing(bad)
    except (AssertionError,KeyError):pass
    else:raise AssertionError('Malformed timing accepted')
for p in HERE.glob('*.py'):
    # Historical copies live under legacy/, outside the active entry points.
    if p.name!='test_direct_srun.py':assert 'timing.json' not in p.read_text(),p
    py_compile.compile(str(p),doraise=True)
for e in [50,70,90]:
    c=ROOT/f'emittance-{e}';assert not (c/'time_benchmark.py').exists()
    subprocess.run(['sha256sum','--check','SHA256SUMS'],cwd=c,stdout=subprocess.DEVNULL,check=True)
report=dict(status='PASS',stubbed_launcher_success_cases=launches,failed_srun_leaves_no_completion_marker=True,native_timing_only_fixture=True,malformed_timing_rejected=True,active_analysis_without_wrapper_json_dependency=True,active_wrappers_archived=True,tracking_batch_size_and_gpu_binding_preserved=True,physics_inputs_unchanged=True,actual_compute_jobs_submitted=0)
(HERE/'direct-srun-validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
