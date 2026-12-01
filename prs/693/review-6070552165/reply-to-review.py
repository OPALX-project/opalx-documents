"""Reply to the five authorized review threads after verifying the pushed head."""
from pathlib import Path
import json
import subprocess
repo=Path('/Users/adelmann/git/opalx-tps')
root=Path(__file__).parent
records=json.loads((root/'commits.json').read_text())
head=records[-1]['hash']
pr=json.loads(subprocess.check_output(['gh','pr','view','693','--repo','OPALX-project/OPALX','--json','headRefOid'],cwd=repo,text=True))
assert pr['headRefOid']==head
links=[f'[{r["hash"][:12]}](https://github.com/OPALX-project/OPALX/commit/{r["hash"]})' for r in records]
validation='The full committed suite passed: **173/173 CTest entries**, including **nine two-rank MPI entries**, on macOS with Clang 21.1.8/OpenMP.'
bodies=[
 (4705493328,
  f'Fixed and pushed in {links[0]}. The reader now retains the declared degree together with its matching coefficient allocation, and the metadata-only degree setter is removed. Regressions cover sparse linear, constant-only and zero degree-3 series with 1, 2 and 6 variables, followed by negation, addition and repeated serialization.\n\n'
  f'{validation} The final local run also passed **174/174** entries, including a separately added comprehensive TPS test that remains uncommitted and was deliberately excluded from this push. The full build, formatting/diff checks and TPS Doxygen generation passed; Doxygen reported zero warnings.\n\n'
  'ASan remains deferred and was not run for these changes. No CUDA/HIP hardware validation was performed locally; the Enge regression explicitly exercises its cached host-mirror path on CPU.'),
 (4705540403,
  f'Fixed in {links[1]}, with the general interval handling completed separately in {links[5]}. Filters including order zero retain scalar coefficients; composing quadratic and linear components with 0, 2 and -3 now returns the expected constants.\n\n'
  'The follow-up also intersects the requested range with the stored degree, returns a variable/precision-preserving zero for an empty intersection, and validates negative/reversed bounds before indexing. Regressions exercise cold/warm caches, mixed-degree vectors, finite precision and extreme bounds.\n\n'+validation),
 (4705548297,
  f'Fixed in {links[2]}. `Vps::truncate` returns the computed projection and leaves the input unchanged. The separate interval-contract fix {links[5]} now delegates truncation to the same validated filter path, including for empty vectors.\n\n'
  'Regressions cover orders 0 through 3 with mixed quadratic, linear and scalar components, checking exact evaluations, dimensions, precision metadata and nonmutation.\n\n'+validation),
 (4705567323,
  f'Fixed in {links[3]}. `setConfig()` invalidates the cached host coefficients and all derivative index views, matching the other owned configuration setters. The existing serialized-update contract and production dispatch are retained.\n\n'
  'The regression warms the order-12 cache, replaces it with an independently allocated configuration, and compares scalar, explicitly forced host-mirror and batched evaluation at orders 0, 3, 6 and 12. Forcing the mirror path makes the regression meaningful on host-accessible CPU backends as well.\n\n'+validation),
 (4705581246,
  f'Fixed in {links[4]}, with alias-safe invalidation completed separately in {links[6]}. Fresh unmapped lattices skip the all-element invalidation scan. Potentially shared element lists are handled conservatively: a different lattice can publish attachments onto shared owners without setting the local pass pointer.\n\n'
  'Copy construction, assignment, merge and swap now carry the alias state; clearing maps retains it so later publication cannot bypass invalidation. Regressions cover seven sharing routes in both publication directions, clear/republish/repeated append, ownerless passes and ordinary unmapped construction. The retained immutable pass snapshots remain readable. There are no timing-threshold assertions.\n\n'+validation),
]
existing_pages=json.loads(subprocess.check_output(['gh','api','--paginate','--slurp','repos/OPALX-project/OPALX/pulls/693/comments'],cwd=repo,text=True))
existing=[comment for page in existing_pages for comment in page]
replies=[]
for parent,body in bodies:
 path=root/f'reply-{parent}.txt'
 path.write_text(body+'\n')
 found=next((c for c in existing if c.get('in_reply_to_id')==parent and c.get('body','').rstrip()==body.rstrip()),None)
 if found is None:
  result=subprocess.check_output(['gh','api','--method','POST',f'repos/OPALX-project/OPALX/pulls/693/comments/{parent}/replies','-F','body=@'+str(path)],cwd=repo,text=True)
  found=json.loads(result)
 assert found.get('in_reply_to_id')==parent
 replies.append(dict(parent=parent,id=found['id'],url=found['html_url'],body=found['body']))
 (root/'review-replies.json').write_text(json.dumps(replies,indent=2)+'\n')
 print(found['html_url'],flush=True)
print('Posted or verified all five review-thread replies.',flush=True)
