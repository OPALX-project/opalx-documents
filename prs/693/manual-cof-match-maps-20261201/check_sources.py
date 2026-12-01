"""Verify interface coverage, retained content and final local revision records."""
from pathlib import Path
import json,re,subprocess,hashlib,difflib
ROOT=Path('/Users/adelmann/git/opalx-manual');CODE=Path('/Users/adelmann/git/opalx-match');HERE=Path(__file__).resolve().parent
match=(ROOT/'user-guide/matching.qmd').read_text();source=(CODE/'src/Track/MatchCmd.cpp').read_text();ctor=source.split('MatchCmd::MatchCmd()')[1].split('registerOwnership')[0]
attrs=sorted(set(re.findall(r'itsAttr\[([A-Z_]+)\]',ctor)))
assert len(attrs)==11
for attr in attrs:assert f'| `{attr}` |' in match,attr
cof=(ROOT/'user-guide/tracking.qmd').read_text().split('{#opalx-cof-command}',1)[1]
for attr in ('LINE','BEAM','DT','MAXSTEPS','T0','TIMEINTEGRATOR','MAXPATH','SECTION','GEOMTOL','ANGLETOL','METHOD','DIMENSION','JACOBIAN','X','PX','Y','PY','MAXIT','XTOL','PTOL','FDSTEP','SCALES','DAMPING','OUTPUT'):assert f'`{attr}`' in cof,attr
opts=(ROOT/'user-guide/options.qmd').read_text()
for attr in ('ENABLELINEARTRANSFERMAPS','LINEARTRANSFERMAPRICHARDSON','LINEARTRANSFERMAPSTEPS','LINEARTRANSFERMAPINTEGRATOR'):assert f'| `{attr}` |' in opts
assert 'prototype' not in match
assert 'schema version 1 for zero current and version 2 for KV' in match
assert 'name check does not detect changes' not in cof
assert (ROOT/'HANDOFF.md').read_bytes()==(HERE/'before/HANDOFF.md').read_bytes()
# Preserve retained OPAL prose; strip only the new scroll wrappers around old tables.
def legacy(s):
 return re.findall(r'^::: \{\.feature-opal\}\n(.*?)^:::\s*$',s,re.M|re.S)
def strip_wrappers(s):
 return re.sub(r'^::: \{\.table-responsive[^\n]+\}\n(\|.*?)(^:::\n)',lambda m:m[1],s,flags=re.M|re.S)
for name in ('user-guide/tracking.qmd','user-guide/options.qmd','user-guide/beam-distributions.qmd','user-guide/field-solver/index.qmd'):
 old=(HERE/'before'/name).read_text();now=(ROOT/name).read_text()
 # Wrappers are inserted only around tables; compare their contents, ignoring fence lines.
 assert legacy(strip_wrappers(old))==legacy(strip_wrappers(now)),name
for name in ('user-guide/tracking.qmd','user-guide/options.qmd'):
 new=(ROOT/name).read_text();before=(HERE/'before'/name).read_text()
 # All user-added correction IDs already present in those pages survive.
 assert set(re.findall(r'\{#(ug-[^}]+)\}',before))<=set(re.findall(r'\{#(ug-[^}]+)\}',new)),name
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=CODE,text=True).strip()=='9496cd90e9f93688a25bca12f9a6b19baa3d9f0c'
assert not subprocess.check_output(['git','status','--porcelain'],cwd=CODE,text=True).strip()
files=['_quarto.yml','assets/scripts/sidebar-page-toc.html','physics/linear-transfer-maps.qmd','reference/commands.qmd','reference/file-formats.qmd','troubleshooting/known-limitations.qmd','user-guide/beam-distributions.qmd','user-guide/field-solver/index.qmd','user-guide/options.qmd','user-guide/tracking.qmd','user-guide/matching.qmd','cof-match-maps-review.qmd']
records=[]
for i,name in enumerate(files,1):
 old=(HERE/'before'/name).read_text() if (HERE/'before'/name).exists() else ''
 new=(ROOT/name).read_text();diff=''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='before/'+name,tofile='after/'+name))
 records.append({'id':f'CM-F{i:02d}','file':name,'source_revision':'9496cd90e9f93688a25bca12f9a6b19baa3d9f0c','status':'applied_local_review','authorization':'User requested revisions and local renders; no publication','sha256':hashlib.sha256(new.encode()).hexdigest(),'diff':diff})
(HERE/'final-changes.json').write_text(json.dumps(records,indent=2,ensure_ascii=False)+'\n')
(HERE/'task.patch').write_text(''.join(r['diff'] for r in records))
result={'match_attributes':attrs,'cof_attributes_checked':24,'global_map_controls_checked':4,'legacy_text_preserved':True,'stable_correction_ids_preserved':True,'unrelated_manual_handoff_unchanged':True,'source_checkout_clean':True,'manual_files_in_scope':files,'publication':'not_authorized'}
(HERE/'source-checks.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
