# TPS root formatting — 2026-11-25

User authorized removing TPS clang-format override, formatting, committing and pushing.
The previous validated shared-exception/copyright cleanup was committed separately
as 97c11a730 (Use shared OPALX exceptions in TPS).

Removed src/tps/.clang-format and unit_tests/tps/.clang-format. Ran clang-format
21.1.8 on all 45 C++ files under those source/test trees using OPALX root style.
44 files changed. Byte-for-byte verified that each changed file is exactly the
root-style formatter output from its committed original. No manual C++ edits in
this formatting step. Root formatting dry run and git diff --check pass.

Full rebuild running; full CTest and focused Doxygen follow. Logs under
/tmp/opalx-tps-root-format-{build,tests,doxygen}.log. Formatting commit and both
commit pushes remain pending validation. No baseline or unrelated files changed.

Completed: full build passed; all176 CTest cases pass in69.02s, including
one-/two-rank integration; focused Doxygen zero warnings. Format/diff checks pass.
Formatting committed as69b06d904. Both97c11a730 and69b06d904 pushed to the
existing issue692 branch; PR693 head verified69b06d904e6bab2ea3bc740bcc061d2379979dbb.
Source working tree clean. Remote GPU CI validation remains external.
