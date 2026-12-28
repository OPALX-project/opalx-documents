# Issue 551 FINT and fringe-geometry investigation
Goal: use reproduction bundle and primary sources to propose consistent semantics,
without changing production field model. Prior R34 endpoint/frame mismatch resolved.
Current scope: derive profile integral and Maxwell consistency; compare arc/perp
on matched sections and examine finite-gap versus asymptotic edge equivalence.
Sources: bundle unchanged; MAD-X element manual full-gap definition; COSY 10.2 manual;
Muratori/Jones/Wolski 2015 PRSTAB 18 064001.
Findings: native FINT is additive half-gap; parser default FINT=.5; arc code uses
straight-coordinate derivatives in curved chart; investigate missing metric factors.
Existing RBEND profile route explicitly forbids FINT and uses profile focusing only.
Status: complete; CONVENTION-PROPOSAL.md records evidence and recommended contract.
Changed files: new analyze_convention.py, verify_analysis.py, proposal, state and
CSV/JSON/log artifacts under this task directory only; originals unchanged.
Findings: K_profile=.369458482966; shrinking-gap K_equivalent tends to .09522919
for arc and .36945848 for perp, with legacy FINT adding FINT/2. The current
curved chart has leading-order curl residuals (missing metric) and Bx-only added
FINT has nonzero curl at y=0. Perp experiment is consistent only to its retained
Taylor order; not an exact replacement field. COSY FR3 applies a symmetry
reference adjustment; need FR2.5/common-frame data to attribute residual 1.6%.
Proposal: full-gap TOTAL per-edge FINT, face-normal smooth profile field derived
from a potential; fixed profile derives K and rejects inconsistent FINT; no
added kick. Separate effective edge reference, preserve legacy explicitly.
Optional future total-integral profile stretch demonstrated numerically.
Tests: all bundle checksums; nine-case vertical variational gap sweep at g/10
and g/20; original finite-difference crosscheck; analytic and numerical curl
checks plus y scaling; integral/area-preserving target-profile quadrature.
All checks passed; no production tolerance changes. New scripts reviewed.
No new native binary runs; preceding one/two-rank check covers unchanged code.
Limitations: no complete 6x6 or nonlinear/finite-angle candidate validation;
no COSY runtime in bundle; no exact COSY residual attribution. No production
field changes, baseline regeneration, manual edits or remote posting.
Next: discuss convention proposal; then derive/validate replacement field with
common sections and potential construction before any production implementation.

Superseding update 2026-12-01: standalone exact candidate was derived/validated
in ../issue551-maxwell-field-20261127. Eremey comment 7289756288 confirms R34
correction and reports matched FR2.5 agreement for on-momentum vertical block;
the former 1.6% discrepancy is resolved. Full external 6x6 remains open. See that
directory's HANDOFF.md and EREMEY-REPLY-20261201.md for current next steps.
