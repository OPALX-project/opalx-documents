### Latest integrated validation — transverse KV outer iteration

Published [69763c5b735b](https://github.com/OPALX-project/OPALX/commit/69763c5b735bcf6e3375624e7b9aa32a489f0cb9) on `694-add-named-match-command-part1` / PR #699. Committed file hashes match the successful full-suite snapshot.

The input-free C++ fixture constructs a native sector-bend/drift/quadrupole DBA cell for 250 MeV electrons, with normalized RMS x/y emittances 2e-6 / 7e-6 m. It uses production actual external half-maps, DOP853 at DT=12.5 ps and one FD Richardson level. Independent hard-edge optics plus scalar KV envelope/particle-map RK4 integration supply the reference; no production matching/tensor/transport routine enters that oracle.

At fixed current **1000 A**, all tested NS values converge from the zero-current seed in **23 outer iterations**:

| NS | Fresh periodic residual | Matched covariance discrepancy from independent KV | Qx | Qy |
|---:|---:|---:|---:|---:|
| 2 | 9.58418e-9 | 3.04377e-4 | 0.663628164 | 1.651270819 |
| 4 | 9.57116e-9 | 7.59636e-5 | 0.663751105 | 1.651238939 |
| 8 | 9.56785e-9 | 1.89817e-5 | 0.663781785 | 1.651230979 |
| 16 | 9.56751e-9 | 4.74344e-6 | 0.663789451 | 1.651228989 |
| 32 | 9.56875e-9 | 1.18435e-6 | 0.663791367 | 1.651228492 |
| Independent coasting KV | — | — | 0.663792006 | 1.651228326 |

Residual/error metric: `||D^-1*(A-Sigma)*D^-1||_F/2`, `D=diag(sqrt(Sigma_ii))`; the independent reference supplies the error scaling. Q values are six times the matched cell phase on the verified DBA branch. They are transverse coasting-model tunes, not a finite-bunch 6D eigenanalysis. High electron currents are formal numerical test parameters.

- Covariance refinement ratios: **4.00688, 4.00195, 4.00166, 4.00511**; observed orders **2.00060–2.00248**, consistent with second-order NS transport. At NS=32, tune differences are **6.39e-7 horizontally / 1.66e-7 vertically**, with frozen-update residual **5.94e-9**. NS and density-iteration convergence are separate requirements.
- At **100 A, NS=16**, convergence takes **22 iterations** with fresh residual **6.13e-9**. Qx=0.7590575656550 and Qy=1.6855701037248, versus independent 0.7590578186134 / 1.6855700324740. Zero-current recovery also passes.
- **Eight new GTest regressions** cover the shared canonical linear entry, zero-current/KV agreement and NS refinement, seed/damping independence, prescribed actions, reversed plane order, ambient TPS order, invalid inputs and failure/no-result behavior, a second nonzero current, skew-coupling rejection and continued overlap rejection.
- Full covariance/Jacobian, phases, residual and iteration count agree exactly across ranks in the DBA test. C++ fixtures only; no OPAL input-file runs are added to unit tests.
- **193/193 CTest targets passed**, including **all 17 two-rank MPI targets**, in **75.02 seconds**. No CTest target skipped and no new regression skipped. Existing configured launcher: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8`.
- **Seven existing conditional GTest cases skipped:** optional machine-map benchmark; two single-rank aggressive-sync cases; FFT decomposition; two pair-load-balancing configurations; P3M parallel-only coverage. **Skip-count clarification:** successful JUnit stdout is truncated at 1024 bytes, so the earlier five-case summary was incomplete. This inventory and the numerical tables come from the retained complete CTest `LastTest.log`.
- Full Release/OpenMP Clang 21.1.8 build, focused Doxygen, clang-format dry-run/Werror and diff checks passed with **zero compiler/Doxygen warnings**. All eight committed source/build/test files match the tested hashes. Original DBA inputs are unchanged. CPU/OpenMP and MPI were validated locally; no local CUDA/HIP hardware run is claimed.

The result establishes a self-consistent uncoupled transverse coasting covariance and supported frozen particle modes. Collective envelope stability, finite-bunch longitudinal/6D equilibrium and MATCH parser integration remain separate work. **Overlaps remain explicitly deferred.**

Local reproducible evidence: `~/git/opalx-documents/prs/693/match-694/transverse-kv-iteration/` (report, source hashes, complete/focused CTest logs, JUnit/inventory, comparison tables, figures and diff).

