"""Verify every main tune row and the optional native current-scan archive."""
from pathlib import Path
import json,re,zipfile,hashlib
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent;PACK=HERE/'manual-package';ROOT=Path('/Users/adelmann/git/rings/match-test')
rows=json.loads((HERE/'analysis.json').read_text());frame=pd.read_csv(PACK/'tunes.csv')
assert len(rows)==len(frame)==32
for r in rows:
 row=frame[(frame.case==r['case'])&(frame['mode']==r['mode'])&(frame.ranks==r['ranks'])].iloc[0]
 for key in ('cof_Qx','cof_Qy','match_nu_x','match_nu_y'):
  if r.get(key) is None:assert pd.isna(row[key])
  else:assert abs(row[key]-r[key])<1e-14
 if r['mode']=='zero-current' and r['match']:
  assert np.allclose([r['match_nu_x'],r['match_nu_y']],np.mod([r['cof_Qx'],r['cof_Qy']],1),rtol=0,atol=1e-12)
manifest=json.loads((HERE/'tune-validation/scan-inputs-sha256.json').read_text())
tokens=lambda s:re.sub(r'\s+','',re.sub(r'//[^\n]*','',s))
with zipfile.ZipFile(PACK/'dba-kv-tune-scan.zip') as archive:
 assert len(archive.namelist())==11
 for name,digest in manifest.items():
  source=ROOT/'dba/kv-tune-scan'/name
  assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
  assert archive.read('dba-kv-tune-scan/'+name)==source.read_bytes()
  match=re.fullmatch(r'current-(\d+)A-ns(\d+)\.in',name);current,ns=map(int,match.groups())
  for rank in (1,2):
   tested=HERE/'tune-validation/runs'/f'I{current:05d}-ns{ns}-np{rank}'/'scan.in'
   assert tokens(source.read_text())==tokens(tested.read_text())
summary=json.loads((HERE/'tune-validation/summary.json').read_text())
assert summary['native_runs']==20 and summary['converged']==12 and summary['rejected']==8
assert summary['rank_results_identical']
assert summary['reference_history_max_tune_change']==0
assert (PACK/'reference/kv_reference.cpp').read_bytes()==(HERE.parent/'dba-kv-tune-depression/kv_reference.cpp').read_bytes()
assert not list(ROOT.rglob('*.py'))
result={'main_run_tune_rows':32,'cof_full_tune_pairs':24,'main_match_fractional_pairs':18,'unstable_cof_rows':8,'supplementary_scan_inputs':10,'supplementary_native_runs':20,'converged_scan_runs':12,'rejected_scan_runs':8,'scan_input_numerics_match_both_rank_runs':True,'no_python_in_ring_examples':True,'reference_source_unchanged':True}
assert sum(r.get('cof_Qx') is not None for r in rows)==result['cof_full_tune_pairs']
assert sum('match_nu_x' in r for r in rows)==result['main_match_fractional_pairs']
(HERE/'tune-validation/package-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
