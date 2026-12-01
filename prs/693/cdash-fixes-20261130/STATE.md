# CI fixes published — task complete

Checkout: /Users/adelmann/git/opalx-match
Branch: 694-add-named-match-command-part1
Commit: 3d5503e58ddb44b866cbfe319bf35d52dc3d2cfb
Commit URL: https://github.com/OPALX-project/OPALX/commit/3d5503e58ddb44b866cbfe319bf35d52dc3d2cfb
Origin and PR #699 head verified at this commit; source working tree clean.

User explicitly authorized commit/push and updates to #694 and PR #699.
Seven committed files match the tested SHA-256 snapshot, verified before/after
committing. No unit tests were repeated merely for publication.

Updates published and read back verbatim:
- https://github.com/OPALX-project/OPALX/issues/694#issuecomment-7269007609
- https://github.com/OPALX-project/OPALX/pull/699#issuecomment-7269010248
Both descriptions were also refreshed; #694 remains open and PR #699 remains
open. The PR review summary remains concise (525 words).

Validation: Release199/199passed22.85s; Debug199/199passed312.86s;20two-rank
targets in each. Seven pre-existing conditional GTest skips, no target/new
regression skipped. Local builds/focusedDoxygen/format/diff checks clean.
DBA isolatedDebug95.95->62.67s,34.68percentfaster;19numericlinesidentical.
Command ownership isolatedDebug161.96s. Existingtolerances/timeouts/launch
prefixes unchanged, exactGTestfiltercoverage audited.

CUDA/HIP verification pending CI, explicitly stated in remote updates. The
user will inspect CI; no monitor/automation started. IPPL policy deprecation
is separate upstream housekeeping. Overlapping elements remain deferred.

Canonical evidence: RESULTS.md, results.json, publication.json and
publication-verified.json. No example/document repository commit or push.
No remaining required local work or task-owned running process.
