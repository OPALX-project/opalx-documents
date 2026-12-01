# TPS discovery — 2026-11-23

Goal: locate original OPAL C++ TPS and determine standalone build requirements.
Found in local OPALX history: src/Classic/Algebra, removed by fa9762368190ea2caf9098347c5d85b86808013f (2023-06-18). Baseline parent: 1c440f70a1c85aa4bfc20d415fbf3725144a5e98.
Inspection extraction: /tmp/opal-tps-inspect (temporary). No existing source files changed.
Build: Apple Clang 21, C++17, all five Algebra .cpp plus Utilities ClassicException, ArithmeticError, DivideError, DomainError, FormatError, LogicalError, CLRangeError, SizeError, SingularMatrixError .cpp compiled unmodified. Archived as build/libopal_tps.a.
Includes: src/Classic and src. No third-party includes observed in dependency closure.
Smoke: six variables, order 3; multiplication and exp constant/linear coefficients pass after setting Tps<double>::setGlobalTruncOrder(3). Without explicit global truncation, initial smoke terminated with std::bad_alloc. This initialization requirement needs dedicated investigation.
Historical CMake uses add_opal_sources; replace with standalone library target, install headers preserving Algebra/ and Utilities/ paths, export target, add tests.
Historical src/Copyright.readme states GPLv3; preserve source notices and license.
Next: durable standalone extraction and CMake packaging, numerical coverage for composition/differentiation/inversion, investigate global state and allocation. No performance or MPI/thread-safety validation performed. No pushes.
