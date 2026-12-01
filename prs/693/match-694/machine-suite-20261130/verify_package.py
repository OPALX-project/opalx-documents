"""Check staged examples against tested decks, complete cohorts and provenance."""
from pathlib import Path
import hashlib,json,re,subprocess,zipfile
HERE=Path(__file__).resolve().parent
ROOT=Path('/Users/adelmann/git/rings/match-test')
PACK=HERE/'manual-package'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
tokens=lambda p:re.sub(r'\s+','',re.sub(r'//[^\n]*','',p.read_text()))
rows=json.loads((HERE/'analysis.json').read_text())
inputs=json.loads((HERE/'inputs.json').read_text())
jobs=[j for j in json.loads((HERE/'run-results.json').read_text()) if j['case']!='dba']
jobs += [j for j in json.loads((HERE/'default-dba-results.json').read_text()) if j['turns']==1]
assert len(inputs)==16 and len(jobs)==len(rows)==32
for j in jobs:
    source=ROOT/j['case']/(j['mode']+'.in')
    tested=Path(j['directory'])/source.name
    assert tokens(source)==tokens(tested),j['tag']
for item in inputs:
    assert sha(Path(item['input']))==item['sha256']
for case,mode in {(r['case'],r['mode']) for r in rows}:
    pair=[r for r in rows if (r['case'],r['mode'])==(case,mode)]
    assert sorted(r['ranks'] for r in pair)==[1,2]
    for key in ('status','cof_json_sha256','match_json_sha256'):
        assert pair[0].get(key)==pair[1].get(key),(case,mode,key)
complete=[r for r in rows if r['status']=='complete']
assert len(complete)==18 and all(r['cof'] for r in rows)
for r in complete:
    assert r['finite'] and r['particles']==r['unique_ids']==r['first_return_particles']==r['first_return_unique_ids']
    assert r['complete_first_return']
assert len([r for r in rows if r['status']=='overlap guard'])==6
assert len([r for r in rows if r['status']=='unstable modes'])==8
assert len(json.loads((HERE/'map-convergence-results.json').read_text()))==9
assert all(j['exit_code']==0 for j in json.loads((HERE/'map-convergence-results.json').read_text()))
manifest=json.loads((PACK/'inputs-sha256.json').read_text())
assert len(manifest)==18
with zipfile.ZipFile(PACK/'match-examples-inputs.zip') as archive:
    assert len(archive.namelist())==19
    assert sum(n.endswith('.in') for n in archive.namelist())==16
    assert not any(n.endswith('.py') for n in archive.namelist())
    for name,digest in manifest.items():
        assert sha(PACK/'inputs'/name)==digest
        assert hashlib.sha256(archive.read('inputs/'+name)).hexdigest()==digest
        assert sha(ROOT/name)==digest
provenance=json.loads((HERE/'provenance.json').read_text())
for name,digest in provenance['fieldmaps'].items():assert sha(ROOT/'fieldmap'/name)==digest
assert sha(Path('/Users/adelmann/git/opalx-match/build_openmp/src/opalx'))==provenance['binary_sha256']
repo='/Users/adelmann/git/opalx-match'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()==provenance['git_head']
assert not subprocess.check_output(['git','status','--porcelain'],cwd=repo,text=True).strip()
result={'input_pairs':8,'canonical_runs':32,'cof_converged':32,'completed_runs':18,'guard_rejections':6,'unstable_rejections':8,'complete_first_return_cohorts':18,'matching_refinement_runs':9,'input_archive_members':19,'tested_numerical_decks_equal':True,'rank_cof_match_json_identical':True,'source_tree_clean':True,'binary_and_fieldmap_hashes_unchanged':True}
(HERE/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
