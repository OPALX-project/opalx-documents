"""Verify the saved standalone baseline without rerunning or registering unit tests."""
from pathlib import Path
import hashlib,json,subprocess
import h5py,numpy as np,pandas as pd
ROOT=Path('/Users/adelmann/git/rings/PSI-Injector2/match-zero-current')
REPO=Path('/Users/adelmann/git/opalx-match')
REPORT=Path(__file__).resolve().parent
metrics=pd.read_csv(ROOT/'metrics.csv')
assert len(metrics)==18
max_polynomial_error=0.
for label in metrics['case']:
    case=ROOT/label
    result=json.loads((case/'baseline.json').read_text())
    assert 'separate strict guard rejected' in result['overlap_guard']
    data=np.load(case/'comparison.npz')
    predicted=data['initial']@np.array(result['common_time_mechanical_matrix']).T
    error=np.max(np.abs(predicted-data['tps']))
    assert error<1e-15
    max_polynomial_error=max(max_polynomial_error,float(error))
    log=(REPORT/f'native-{label}.log').read_text()
    assert 'completed directed turn 1,' in log
    assert metrics.loc[metrics['case']==label,'particles'].iloc[0]==256
    with h5py.File(case/'track.h5') as file:
        group=file['Step#0']
        assert len(np.unique(group['id'][:]))==256
        assert abs(group['q'][:].sum()-4.10157218304e-17)<1e-28
for name in ['overlap-guard','overlap-guard-interior']:
    assert 'overlaps are deferred' in (REPORT/f'{name}.log').read_text()
seam=(REPORT/'overlap-guard-source-seam.log').read_text()
assert 'supports=SM0 SM7' in seam and 'supports=SM7' in seam and 'supports=SM0 ' in seam
assert metrics['maximum_relative_momentum_drift'].max()<2e-11
assert not subprocess.check_output(['git','status','--porcelain'],cwd=REPO).strip()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
provenance=json.loads((ROOT/'provenance.json').read_text())
assert hashlib.sha256((ROOT/'bfield.dat').read_bytes()).hexdigest()==provenance['fieldmap_sha256']
assert hashlib.sha256((Path(provenance['source'])/'bfield.dat').read_bytes()).hexdigest()==provenance['fieldmap_sha256']
fine=np.load(ROOT/'dt2p5-fd1000/comparison.npz');parallel=np.load(ROOT/'mpi2-fine-fd1000/comparison.npz')
rank_dr=float(np.max(np.abs(fine['native_lab_position']-parallel['native_lab_position'])))
rank_du=float(np.max(np.abs(fine['native_lab_momentum']-parallel['native_lab_momentum'])))
assert rank_dr<1e-12 and rank_du<1e-12
integrated=(REPORT/'native-maps.log').read_text()
assert 'maps=1' in integrated and 'Combined one-turn linear transfer map' in integrated
assert 'completed directed turn 1,' in integrated
native_map_comparison=json.loads((ROOT/'native-maps/map-enable-comparison.json').read_text())
assert native_map_comparison['identical_particle_values']
summary=dict(native_integrated_map_generation=True,native_map_enable_particle_output='bit-for-bit identical',status='completed_with_blockers',source_commit=head,study_directory=str(ROOT),
    native_cases_completed=19,tps_cases_completed=18,particles_per_case=256,
    rank_counts=[1,2],ids_counts_charge_preserved=True,
    strict_guard='REJECTED at original seam and during interior-start traversal',
    overlaps_deferred=True,guard_unchanged=True,space_charge='NONE',
    map_method='DOP853 finite differences + Richardson1 + production TPS segment composition',
    particle_method='ordinary native device Boris, directed one-turn stop',
    finest_main_case=metrics[metrics['case']=='dt2p5-fd1000'].iloc[0].to_dict(),
    maximum_rank_position_difference_m=rank_dr,maximum_rank_momentum_difference=rank_du,
    maximum_polynomial_matrix_evaluation_difference=max_polynomial_error,
    source_tree_changed=False,unit_test_inputs_added=False,committed=False,pushed=False,
    matchradial_attribute='suggested by user; discussion/implementation explicitly deferred',
    matching_acceptance='NOT established; map diagnostics exceed unchanged tolerance')
(REPORT/'result.json').write_text(json.dumps(summary,indent=2)+'\n')
files=[p for p in ROOT.rglob('*') if p.is_file() and p.suffix in {'.in','.py','.cpp','.dat','.json','.h5','.npz','.csv'} and '.mplconfig' not in p.parts]
hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
(REPORT/'study-source-results-sha256.json').write_text(json.dumps(hashes,indent=2)+'\n')
print(json.dumps(summary,indent=2))
