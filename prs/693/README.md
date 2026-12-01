# PR 693 conversation documents

Store subsequent Markdown conversation notes, audits and handoffs in this directory.
The TPS docs directory was fully archived here and removed from the OPALX source
tree on 2026-11-25. Its Doxygen template now lives in cmake/Doxyfile.tps.in;
source API documentation remains available. Standalone documentation copies are snapshots. Loose conversation notes
and temporary issue/PR drafts were moved here. Issue #694 MATCH planning is retained
alongside the discussion that produced it.

- PR: https://github.com/OPALX-project/OPALX/pull/693
- TPS issue: https://github.com/OPALX-project/OPALX/issues/692
- Separate MATCH issue: https://github.com/OPALX-project/OPALX/issues/694
- Current conversation state: [HANDOFF-TPS.md](HANDOFF-TPS.md)

## File inventory

| File | Operation | Original location |
| --- | --- | --- |
| HANDOFF-TPS.md | move | /Users/adelmann/git/opalx-tps/HANDOFF-TPS.md |
| discovery/HANDOFF-TPS.md | move | /Users/adelmann/git/opalx/HANDOFF-TPS.md |
| standalone/HANDOFF.md | move | /Users/adelmann/git/opal-tps/HANDOFF.md |
| tps-docs/code-review.md | copy | /Users/adelmann/git/opalx-tps/src/tps/docs/code-review.md |
| tps-docs/linear-map-algebra.md | copy | /Users/adelmann/git/opalx-tps/src/tps/docs/linear-map-algebra.md |
| tps-docs/linear-migration-audit.md | copy | /Users/adelmann/git/opalx-tps/src/tps/docs/linear-migration-audit.md |
| tps-docs/matched-distribution-audit.md | move | /Users/adelmann/git/opalx-tps/src/tps/docs/matched-distribution-audit.md |
| tps-docs/part1-completion-audit.md | copy | /Users/adelmann/git/opalx-tps/src/tps/docs/part1-completion-audit.md |
| tps-docs/persistent-storage.md | copy | /Users/adelmann/git/opalx-tps/src/tps/docs/persistent-storage.md |
| tps-docs/workflow-audit.md | copy | /Users/adelmann/git/opalx-tps/src/tps/docs/workflow-audit.md |
| standalone/README.md | copy | /Users/adelmann/git/opal-tps/README.md |
| standalone/docs/code-review.md | copy | /Users/adelmann/git/opal-tps/docs/code-review.md |
| standalone/docs/workflow-audit.md | copy | /Users/adelmann/git/opal-tps/docs/workflow-audit.md |
| drafts/opalx-match-694-before.md | move | /tmp/opalx-match-694-before.md |
| drafts/opalx-match-694-readback.md | move | /tmp/opalx-match-694-readback.md |
| drafts/opalx-match-694-updated.md | move | /tmp/opalx-match-694-updated.md |
| drafts/opalx-match-issue-current.md | move | /tmp/opalx-match-issue-current.md |
| drafts/opalx-match-issue-verified.md | move | /tmp/opalx-match-issue-verified.md |
| drafts/opalx-match-issue.md | move | /tmp/opalx-match-issue.md |
| drafts/opalx-tps-handoff-before-part1-cleanup.md | move | /tmp/opalx-tps-handoff-before-part1-cleanup.md |
| drafts/opalx-tps-issue692-updated.md | move | /tmp/opalx-tps-issue692-updated.md |
| drafts/opalx-tps-map-issue.md | move | /tmp/opalx-tps-map-issue.md |
| drafts/opalx-tps-pr693-description.md | move | /tmp/opalx-tps-pr693-description.md |

## Source documentation removal

All eight files from `src/tps/docs` are preserved in `tps-docs`, including
`mathematics.dox` and `Doxyfile.in`. Source removal and build/README adjustments
were committed and pushed as `b0e8ebec4aa08762bbb9f5a853ad883086ae4569`.
