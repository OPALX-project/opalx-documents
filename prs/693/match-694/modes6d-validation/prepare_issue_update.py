"""Prepare a narrowly scoped #694 status update, preserving earlier results/restrictions."""
import difflib,json
from pathlib import Path
root=Path(__file__).resolve().parent
before=json.loads((root/'issue-694-before-publication.json').read_text())['body']
body=before
sha='d5d49543bf8fcf392395543997d4173050b4dab3'
link=f'[{sha[:12]}](https://github.com/OPALX-project/OPALX/commit/{sha})'
def replace(old,new):
    global body
    assert body.count(old)==1,old
    body=body.replace(old,new,1)
replace('and the host NS-controlled Strang transport engine are implemented and pushed',
        ', the host NS-controlled Strang transport engine, and stable 6D canonical mode analysis/normalization are implemented and pushed')
# Keep the introductory list grammatical after inserting the new completed stage.
body=body.replace('6D coordinate/TPS-kick adapters , the host', '6D coordinate/TPS-kick adapters, the host',1)
anchor='\n**The initial implementation deals with exactly one fresh bunch'
replace(anchor, f'\n- Stable 6D canonical mode analysis and covariance normalization: {link}. Host spectrum/normal-mode analysis, three-action invariant covariances, Williamson normalization and explicit mode tracking are available. Periodic boundary identification, the self-consistent covariance solver and MATCH command integration remain pending.\n'+anchor)
section='''### Stable 6D modes and normalization — host module implemented

- [x] `opalx::maps::modes6d` in `src/Algorithms/CanonicalModes6D.h/.cpp`, using the existing real double LAPACK dependency. Matrix analysis is host-only; the TPS adapter uses the established serialized host/Kokkos lifecycle.
- [x] Three separated stable conjugate pairs with explicit diagnostics for non-symplectic matrices, growing/non-unit-circle spectra, marginal integer/half-integer modes, phase degeneracy and ill-conditioned bases. Rejected results expose no partial normalized basis. Repeated semisimple modes are conservatively unsupported, not classified as proof of physical instability.
- [x] Real canonical basis `S^T*J*S=J`, including both Krein signs, and invariant covariance `Sigma=S*diag(eps1,eps1,eps2,eps2,eps3,eps3)*S^T`. Require three positive normalized RMS mode emittances [m], without pi, with SPD/periodicity checks. Positions are [m], canonical momenta are species `p/(mc)`.
- [x] Numerical coordinate scales carry `D^T*J*D`, rather than assuming scaling is symplectic. Eigenpair residual, packed eigenbasis conditioning, relative symplectic cancellation and normalized-basis diagnostics are explicit; no eigenvalue snapping or symplectification.
- [x] Cholesky/real skew-Schur Williamson decomposition and restoration of prescribed eigenemittances. Covariances receive equilibrated symmetry/SPD and reconstruction checks. Equal eigenemittances are supported with a nonunique basis; Williamson's sorted action order is not a physical plane/mode label.
- [x] Explicit phase-independent 2D-subspace matching against a reference, testing all six assignments. Reject inadequate overlap, ambiguous assignments and Krein-sign changes instead of silently swapping prescribed actions when principal phases reorder.
- [x] First-order origin-preserving canonical TPS adapter with exact input/output chart equality, explicit interleaved canonical pairs and coordinate units. Remove local chart scales once; reject time/reference/species/gauge mismatches. The caller must establish periodic boundary identification explicitly.
- [x] Doxygen equations/units/numerical policies and 17 C++ regression cases on one and two MPI ranks, including a deterministic 24-case coupled-map/covariance sweep and both existing analytic space-charge kick profiles.

This is spectral stability of the **frozen particle map**, not collective envelope stability of the nonlinear covariance update. Principal phases do not select full tune branches or horizontal/vertical/longitudinal labels. The existing MATCH command still computes its transverse 4D zero-current result with two emittances and separately prescribed longitudinal widths; this module does not change that input contract. Periodic orbit/time/frame/gauge identification, the longitudinal constraint, self-consistent periodic iteration, MATCH attributes and the particle adapter remain pending. **Overlapping elements remain deferred.**

'''
replace('## Command and distribution contract\n',section+'## Command and distribution contract\n')
replace('### Latest integrated validation — NS/Strang transport commit',
'''### Latest integrated validation — stable 6D modes/normalization commit

- **186/186 CTest entries passed**, including **all 15 multi-rank MPI entries**, in **70.15 seconds**, Release/OpenMP with Clang 21.1.8. Command: `OMP_NUM_THREADS=2 OMP_PROC_BIND=false ctest --test-dir build_openmp --output-on-failure -j 8`; existing configured MPI launcher unchanged. No skipped tests.
- **17 new regression cases passed on both one and two ranks**, through `TestCanonicalModes6D` / `TestCanonicalModes6DMPI`. C++ fixtures only; no OPAL input files are executed.
- Coverage includes independent rotations with both Krein signs; known coupled canonical similarities/invariant covariances; 24 distinct coupled-map/covariance parameter cases per rank; arbitrary numerical action scales, common scales `1e-150`/`1e150` and extreme physical squeezes; hyperbolic/complex-quartet instability; noncanonical unit-circle maps; integer/half-integer, Jordan, degenerate and poorly conditioned spectra.
- Williamson checks include known eigenemittances, covariance reconstruction, independent trace invariants of `(J*Sigma)^(2p)` for p=1,2,3, equal actions, covariance mixing, action restoration, and action preservation through both analytic space-charge kick profiles. Mode tracking tests cover phase reordering, ambiguous overlap and sign changes. TPS tests cover scaling, truncation preservation and invalid boundary metadata/convention/units/order/affine/nonfinite inputs. Deterministic results agree exactly across ranks.
- Full build and focused TPS Doxygen passed with **zero compiler/Doxygen warnings**; formatting and diff checks passed. All six committed files were SHA-256 verified against the tested snapshot before publication. No existing numerical tolerance or 4D analysis behavior changed.
- A spurious skew-diagonal residual found in an extreme-squeeze test was fixed by respecting the exact zero skew diagonal and evaluating the canonical basis residual from its upper triangle. No tolerance was relaxed.
- All earlier MATCH/MOMENTS, tensor, coordinate/kick, NS transport and legacy integration regressions are included in this full suite. CPU/OpenMP checked locally; no local GPU validation claimed. Local records: `~/git/opalx-documents/prs/693/match-694/modes6d-validation/`.

### Previous integrated validation — NS/Strang transport commit''')
replace('1. Coupled 6D or cyclotron radial–longitudinal matching needs a defined longitudinal model/constraint, appropriate coordinates and stable modes.',
        '1. Coupled 6D or cyclotron radial–longitudinal matching still needs a defined longitudinal model/constraint and appropriate periodic coordinates. Stable canonical 6D mode analysis/normalization is now available as a host building block; it does not establish that the lattice has a supported longitudinal equilibrium.')
replace('**Next implement the periodic covariance iteration**, define its longitudinal constraint and stable 6D mode handling, then wire the analytic model/NS attributes into MATCH.',
        f'Stable 6D canonical modes/normalization are also **implemented** in {link}. **Next establish explicit periodic boundary identification and implement the periodic covariance iteration**, defining its longitudinal constraint and using the resolved-mode acceptance/assignment policies, then wire the analytic model/NS attributes into MATCH.')
replace('This issue stays open; periodic space-charge matching, longitudinal/stable-mode policy, MATCH command integration and analytic particle tracking remain future work, building on the completed tensors, coordinate adapters, kicks and host NS/Strang transport.',
        'This issue stays open; periodic space-charge matching, periodic-boundary/longitudinal-constraint policy, MATCH command integration and analytic particle tracking remain future work, building on the completed tensors, coordinate adapters, kicks, host NS/Strang transport and stable 6D modes/normalization.')
(root/'issue-694-modes6d-update.md').write_text(body)
print(''.join(difflib.unified_diff(before.splitlines(True),body.splitlines(True),fromfile='current #694',tofile='proposed #694')))
