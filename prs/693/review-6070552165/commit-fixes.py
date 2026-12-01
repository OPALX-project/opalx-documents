"""Commit only the reviewed patch series through the index; preserve the worktree."""
from pathlib import Path
import json
import subprocess
repo=Path('/Users/adelmann/git/opalx-tps')
root=Path(__file__).parent
manifest=json.loads((root/'patch-manifest.json').read_text())
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()==manifest['baseline']
subprocess.run(['git','diff','--cached','--quiet'],cwd=repo,check=True)
messages=[
 ('Preserve sparse TPS stream storage invariants',
  'Keep the declared stream degree and its coefficient allocation together instead of lowering only maxOrd to the highest nonzero term. Remove the unused metadata-only setter.\n\nRegress sparse linear, constant-only and zero degree-3 series in one, two and six variables, followed by negation, addition and repeated serialization.'),
 ('Retain scalar constants when filtering TPS',
  'Start a filter including order zero at coefficient zero instead of using the scalar getSize(-1) result. This also restores constant-valued map substitutions.\n\nRegress scalar filtering/truncation and quadratic/linear composition with zero, positive and negative constants at explicit and exact orders.'),
 ('Return the projected vector from Vps::truncate',
  'Return the computed component projection rather than the original vector. Document the nonmutating result and retained precision metadata.\n\nRegress orders zero through three with mixed polynomial and scalar components, checking evaluations, dimensions and the unchanged input.'),
 ('Invalidate Enge host mirrors on configuration replacement',
  'Discard cached host coefficients and derivative index views in setConfig, matching the other configuration setters. Keep production host/device dispatch unchanged and document serialized updates.\n\nWarm the cached mirror path on CPU through private test access, replace an independently allocated configuration, and compare scalar, mirrored and batched results through derivative order 12.'),
 ('Skip map invalidation scans for unmapped lattice appends',
  'Guard the all-element invalidation scan on an existing transfer-map pass during ordinary lattice construction. A later shared-owner follow-up also guards potential aliases.\n\nRegress ownerless-pass invalidation and repeated unmapped appends, retaining existing shared-overlap coverage and adding the case to the MPI target.'),
 ('Handle empty TPS filter ranges independently of cache state',
  'Validate nonnegative ordered bounds before indexing, intersect the requested band with the stored degree, and return a variable/precision-preserving zero when the intersection is empty. Own intermediate storage while copying. Validate empty Vps inputs and delegate vector truncation to the same projection contract.\n\nRegress cold/warm caches, scalar and retained-variable constants, mixed-degree vectors, finite precision, extreme orders and invalid ranges on one and two ranks.'),
 ('Invalidate map attachments across shared beamline owners',
  'Track potential shared occurrences through copy construction, assignment, merge and swap. Appends conservatively clear attachments for aliases even without a local pass; ordinary fresh unmapped construction keeps its fast guard. Preserve alias knowledge through clearing, and snapshot self-merge input.\n\nRegress seven sharing paths in both publication directions, including clear/republish and repeated append. Retained immutable pass snapshots remain readable.\n\nValidation of the final combined tree: all 173 committed-suite entries pass, including nine two-rank MPI entries. The final local 174-entry suite also passes with the separate uncommitted comprehensive TPS test. Full Clang/OpenMP build, formatting and TPS Doxygen checks pass with zero documentation warnings.'),
]
records=[]
for entry,(title,body) in zip(manifest['patches'],messages,strict=True):
 patch=root/entry['patch']
 subprocess.run(['git','apply','--cached','--check',str(patch)],cwd=repo,check=True)
 subprocess.run(['git','apply','--cached',str(patch)],cwd=repo,check=True)
 staged=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=repo,text=True).splitlines()
 assert sorted(staged)==sorted(entry['files']),(entry['patch'],staged)
 subprocess.run(['git','diff','--cached','--check'],cwd=repo,check=True)
 message=root/(entry['patch'].removesuffix('.patch')+'-commit.txt')
 message.write_text(title+'\n\n'+body+'\n')
 result=subprocess.run(['git','commit','--file',str(message)],cwd=repo,check=True,capture_output=True,text=True)
 sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
 records.append(dict(patch=entry['patch'],title=title,hash=sha,files=staged))
 (root/'commits.json').write_text(json.dumps(records,indent=2)+'\n')
 print(sha[:12],title,flush=True)
subprocess.run(['git','diff','--cached','--quiet'],cwd=repo,check=True)
print('Committed seven reviewed patches; no working-tree files were rewritten.',flush=True)
