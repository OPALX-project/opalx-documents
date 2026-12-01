# PR693 review fixes — committed, pushed and replied

All seven reviewed fixes were committed separately and pushed to PR693. Remote head verified as `aa3313f99f27fe0207513798add007516fb61ae8`. Concurrent TPS CMake/test/document files remain byte-identical to their pre-commit hashes and are excluded from these commits. The real Git index is empty.

| Commit | Fix |
|---|---|
| [730171f9155f](https://github.com/OPALX-project/OPALX/commit/730171f9155f96d9b5942d9a535328c03653ae66) | Preserve sparse TPS stream storage invariants |
| [890654224f43](https://github.com/OPALX-project/OPALX/commit/890654224f434bd276f20b8fc76b1b3a364a2be9) | Retain scalar constants when filtering TPS |
| [d695770bb96a](https://github.com/OPALX-project/OPALX/commit/d695770bb96a58913c11ae00dcdb25df723fbd47) | Return the projected vector from Vps::truncate |
| [afeec825e530](https://github.com/OPALX-project/OPALX/commit/afeec825e5301629f373e7fe0a9432a20deb46fb) | Invalidate Enge host mirrors on configuration replacement |
| [254c13d87e8b](https://github.com/OPALX-project/OPALX/commit/254c13d87e8b44a2bb44891b6859691a3005028d) | Skip map invalidation scans for unmapped lattice appends |
| [0e366e7a201f](https://github.com/OPALX-project/OPALX/commit/0e366e7a201f44019cb26e2938aac9f50d15cbd6) | Handle empty TPS filter ranges independently of cache state |
| [aa3313f99f27](https://github.com/OPALX-project/OPALX/commit/aa3313f99f27fe0207513798add007516fb61ae8) | Invalidate map attachments across shared beamline owners |

Validation:173/173 committed-suite CTest entries passed including9two-rank MPI entries. The final local174-entry run also passed, including the concurrent uncommitted comprehensive TPS test. Full Clang21.1.8/OpenMP build, formatting/diff checks and TPS Doxygen passed, with zero Doxygen warnings. ASan remains deferred and no GPU hardware was tested locally. No source edits were made during committing/pushing.

All five review replies were read back from GitHub and verified:

- [Thread 4705493328](https://github.com/OPALX-project/OPALX/pull/693#discussion_r4714019000)
- [Thread 4705540403](https://github.com/OPALX-project/OPALX/pull/693#discussion_r4714019191)
- [Thread 4705548297](https://github.com/OPALX-project/OPALX/pull/693#discussion_r4714019331)
- [Thread 4705567323](https://github.com/OPALX-project/OPALX/pull/693#discussion_r4714019505)
- [Thread 4705581246](https://github.com/OPALX-project/OPALX/pull/693#discussion_r4714019672)

Validation details: [generality-results.md](generality-results.md). Full commit records: [commits.json](commits.json). Reply bodies and IDs: [review-replies.json](review-replies.json).
