"""Record production input verification and checksum the completed analysis."""
from pathlib import Path
import datetime, json, shutil, subprocess
from validate_rf_smokes import digest, immutable

base = Path('/flash/project_465002453/2d5-PRAB-PAPER')
a = base / 'analysis'
out = a / 'results/rf-60kv-smokes-20261127'
r = json.loads((a / 'rf-smoke-request-20261127.json').read_text())
assert r['smoke_gate_status'] == 'PASS' and len(r['production']) == 3
assert json.loads((out / 'diagnostics.json').read_text())['status'] == 'PASS'
immutable(base, r)
rows = []
for job in r['production']:
    e = job['emittance']
    run = base / ('emittance-%s/outputs/prod-%s' % (e, job['job']))
    case = json.loads((run / 'case.json').read_text())
    assert case['macroparticles'] == 131072 and case['max_steps'] == 182825
    assert case['dt_s'] == 2e-11 and case['rf']['gap_count'] == 2
    assert case['rf']['voltage_per_gap_V'] == 60000
    assert case['rms_kinetic_energy_spread_MeV'] == .6
    assert digest(run / 'benchmark.in') == r['inputs']['emittance-%s/emittance-%s-prod.in' % (e, e)]
    assert digest(run / 'case.json') == r['inputs']['emittance-%s/emittance-%s-prod.json' % (e, e)]
    assert (run / 'binary.sha256').read_text().split()[0] == r['binary_sha256']
    assert Path((run / 'executable-path.txt').read_text().strip()).resolve() == Path(r['executable']).resolve()
    subprocess.run(['sha256sum', '--check', 'SHA256SUMS'], cwd=str(run / 'input-snapshot'),
                   check=True, stdout=subprocess.DEVNULL)
    rows.append(dict(emittance=e,job=job['job'],run=str(run),
                     input_hash_matches=True,snapshot_checksums=True,
                     nominal_turns=case['nominal_turns'],
                     native_output_created=(run / 'benchmark.stat').exists()))
result = dict(status='PASS',UTC=datetime.datetime.utcnow().isoformat()+'Z',production=rows)
(out / 'production-start-verification.json').write_text(json.dumps(result,indent=2)+'\n')
shutil.copyfile(str(a/'rf-smoke-request-20261127.json'), str(out/'request-at-production-start.json'))
scripts = ['run_rf.sbatch','submit_smokes.py','submit_gate.py','validate_rf.sbatch',
           'validate_rf_smokes.py','update_gate_hash.py','retry_gate.py','inspect_rf1.py',
           'summarize_rf_smokes.py','finalize_rf_smokes.py','read_timing.py','README-rf-smokes.md']
paths = [a/name for name in scripts] + sorted(p for p in out.rglob('*') if p.is_file())
manifest = a / 'rf-smoke-analysis-20261127.sha256'
manifest.write_text(''.join('%s  %s\n' % (digest(p),p.relative_to(a)) for p in paths))
subprocess.run(['sha256sum','--check',manifest.name],cwd=str(a),check=True,stdout=subprocess.DEVNULL)
print(json.dumps(result,indent=2),flush=True)
print('Verified analysis checksum entries',len(paths),flush=True)
