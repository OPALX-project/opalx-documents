# Issue 551 — SBEND conventions and Maxwell-consistent fringe investigation

This is the canonical archive for this discussion and its supporting investigations.
Captured on 1 December 2026. The source investigations remain in the OPALX output
directory; this archive does not change the production field model.

- Issue: https://github.com/OPALX-project/OPALX/issues/551
- Intended OPALX implementation branch: **551-clarify-and-validate-sbend-convention**
- Verified remote branch head: **89288ced694b96d0f50e71c69469f49ae57264e3**
- Chat: **Check OPALX BEND conventions**, already in the Codex **opalx** project.
- Current state and next steps: [handoff.md](handoff.md).

## Discussions

- [Complete user/assistant chat](discussions/codex-chat.md), with
  [structured messages](discussions/codex-chat.json). Messages are chronological;
  early interpretations are historical and may be superseded by later findings.
  Internal reasoning and tool payloads are excluded.
- [GitHub issue and all comments](discussions/github-discussion.md), with raw
  [issue metadata](discussions/github-issue.json) and
  [comment snapshots](discussions/github-comments.json). Live comments may have
  been edited; the chat retains the originally drafted replies.
- The accompanying reproduction email is preserved in the chat.
- [4 December chat supplement](discussions/codex-chat-2026-12-04.md) preserves
  the latest discussion and authorization of the standalone validity/support work.

## Investigations and evidence

| Record | Main document |
|---|---|
| R34 endpoint, frame and drift-removal investigation | [Report](investigations/issue551-r34-20261127/report.md) |
| FINT convention and fringe-geometry investigation | [Convention proposal](investigations/issue551-fringe-convention-20261127/convention-proposal.md) |
| Exact standalone Maxwell-consistent candidate | [Derivation and validation](investigations/issue551-maxwell-field-20261127/derivation.md) |
| Eremey's independent confirmation and revised priorities | [Reply assessment](investigations/issue551-maxwell-field-20261127/eremey-reply-20261201.md) |
| Provisional aperture, overlap and finite-support contract | [4 December study](validity-support-20261204/report.md), [bounds](validity-support-20261204/bounds.md) |
| Candidate implementation | [field_model.py](investigations/issue551-maxwell-field-20261127/field_model.py) |
| Numerical and nonlinear figure | [PNG](investigations/issue551-maxwell-field-20261127/validation_figure.png), [PDF](investigations/issue551-maxwell-field-20261127/validation_figure.pdf), [SVG](investigations/issue551-maxwell-field-20261127/validation_figure.svg) |
| Original supplied bundle, byte-identical | [opalx-551-reproduction.zip](inputs/opalx-551-reproduction.zip) |

Each investigation directory includes its scripts, numerical tables, machine-readable
results and recorded run output. [archive-inventory.json](archive-inventory.json)
records original paths and original/archive hashes. Paths are lowercased for this
repository; logs use a .txt suffix so they are not ignored. Local links in Markdown
were rebased to the archived copies; scientific content was preserved. Duplicate
extracted ZIP members, caches and generated native binary/geometry files are omitted;
the original ZIP and native text run logs are retained.

## Reproduce and maintain

From this directory, with the OPALX Python environment:

~~~sh
~/.venv-h6/bin/python verify-archive.py
~/.venv-h6/bin/python run-checks.py
~~~

The first command checks this folder against the documents repository manifest.
The second reconstructs the original relative layout in a temporary directory,
extracts the supplied bundle and replays the saved-result checks without altering
the archive. Add --full to recompute the standalone investigations and validations.

For the separate 4 December validity/support study:

~~~sh
~/.venv-h6/bin/python validity-support-20261204/study.py
~/.venv-h6/bin/python validity-support-20261204/verify-study.py
~~~

Saved-result verification is included in run-checks.py. The full study recomputes
the aperture and overlap scans, tail bounds, potential transitions, full maps and
nonlinear comparisons. These are standalone tests, not production C++ tests.

Future discussion, decisions and handoffs for issue 551 should be saved here.
Keep the current status in handoff.md and preserve original evidence separately
from new interpretations. Add/update SHA-256 catalogue entries in the repository
manifest whenever this archive changes. No commit or push is part of this capture.
