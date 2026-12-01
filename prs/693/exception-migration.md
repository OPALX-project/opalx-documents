# TPS exception integration — 2026-11-25

Goal: remove the TPS-local copyright file and Error.hpp, reusing OPALX exceptions.

Removed src/tps/Copyright.readme; preserved its exact notice in root NOTICE and
updated TPS attribution references. NOTICE and LICENSE are installed together.
Removed src/tps/Error.hpp and mapped range, divide, domain, format failures to
existing shared OPALX classes; dimensions/preconditions use LogicalError.
A shared header-only Utilities/SingularMatrixError.h derives from ArithmeticError
for precise singular/pivot-floor handling. Other failures still propagate.

Seven existing exception implementations are compiled once in opalx_exceptions,
linked publicly by TPS::tps and transitively by OPALX. No dependency cycle or
second exception implementation is introduced. The target is registered with the existing install/export set; a complete installed-package consumer was not tested.
OpalException is not a std::exception; catches and API documentation were updated.
Map/context standard exceptions and device status values retain their contracts.
The standalone baseline is untouched.

Tests updated for shared types and actual TPS divide/range/domain failures,
including operation/message metadata through OpalException. Include-order,
independent-header and existing singular/determinant validation remain covered.
Full build passes; TPS Doxygen passes with zero warnings. The full 176-case CTest run passed 173 cases. Three exception-test expectations
needed correction: modern_storage still expected std::exception, and integration
metadata expected the mutable accessor while testing a const TPS. After updating
those tests, all three passed in a focused rerun (including two MPI ranks).
No production changes were needed after the full run; all 176 cases are covered. Diff reviewed;
no physics or numerical tolerance changes. Initial mechanical replacement mistakes
in a generic test parameter and include strings were corrected before final build.

Logs: /tmp/opalx-tps-exceptions-{configure,build,tests,doxygen}.log.
No commit/push requested for this change; working tree changes only.

Final validation: TPS public API linked without libopalx/libgtest, exact NOTICE
content verified against original copyright file, all changed C++ passes
clang-format dry run, git diff --check clean. Full-suite log records initial
expectation failures; focused log /tmp/opalx-tps-exceptions-focused.log records
the successful correction. Full build and Doxygen succeeded. No GPU run locally.
