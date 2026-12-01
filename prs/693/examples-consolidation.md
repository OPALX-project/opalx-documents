# TPS example consolidation — 2026-11-25

User requested comparison with unit tests, removal of duplicates, and missing
coverage incorporated into tests referenced by Doxygen. No commit/push requested.

Coverage review:
- examples/maps.cpp: raw drift/kick composition and value covered by workflow_algebra;
  carried its exact analytic composed-Jacobian assertions into that unit test.
- examples/context_maps.cpp: same maps, value, chart/segment composition and Jacobian
  already covered more thoroughly by map_context. Changed initial setup to verify
  default EXACT order and construct without explicit global-order initialization,
  preserving the example's additional initialization claim.
- examples/prepared_evaluation.cpp: PreparedMap/evaluate_one/kernel result covered
  by prepared_map float/double analytic+host comparisons, strided workspaces,
  failure statuses, allocation checks; also actual drift/kick maps covered by
  TestTPSIntegration on one/two ranks. No additional evaluator test needed.

Removed three example files/directory and three CMake registrations. Existing
add_opalx_test launch policy unchanged. Suite count176->173, TPS cases38->35.
Doxyfile.in and cmake/Doxyfile.tps.in use unit_tests/tps as snippet search path.
VpsMap, Map and PreparedMap API documentation references executable unit tests via
@test and @snippet. Snippet markers added to the three existing test files.
Confirmed rendered class HTML contains all three snippets; focused Doxygen has
zero warnings. Full build passes. Full173CTest running, logs
/tmp/opalx-tps-examples-{configure,build,doxygen,tests}.log.

Previous uncommitted NOTICE removal retained. No math implementation or tolerance
changes. Baseline untouched. Remaining: final test result, format/diff check.

Completed validation: all173/173 CTest cases pass, including one/two-rank
TPS integration. Manifest comparison confirms exactly the three example cases
were removed; all other test names retained (35TPS-labelled cases). Changed C++
passes root clang-format dry run; git diff --check clean. No commits/pushes.

2026-11-25 user authorized commit all pending source changes and push.
Committed NOTICE removal and example consolidation as7f8fe06a4
(Consolidate TPS examples into documented unit tests). Push succeeded; PR693
head verified7f8fe06a48d0fab3d439002ac71793803cd115c6; source working tree clean.
Validation:173/173CTest pass68.79s, Doxygen zero warnings, build/format/diff pass.
