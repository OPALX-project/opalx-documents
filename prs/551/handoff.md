# Issue 551 — current state

## Update: 4 December validity/support work completed

The authorized standalone study is complete; see
[report](validity-support-20261204/report.md) and
[derivation](validity-support-20261204/bounds.md).

- Provisional actual-state/query vertical domain: |y|<=.45g. Physical half-gap
  remains .5g. This is a conservative numerical scope choice, not measured
  magnet acceptance.
- Declare radial half-aperture a_x and require
  (rho-a_x)*sin(|theta|/2)>2.35g. The separation proof covers zero-rotation
  sector faces with angle up to pi/2; numerical optics tests use 30 degrees.
- Prefer a vector-potential transition in remote tails: inward2.1--2.35g,
  outward3.4--3.9g. Divergence is preserved analytically, with bounded curl
  instead of exact source-free consistency in those transitions.
- Two-face analytic bounds across |y|<=.5g: field error<2.45e-17 B0,
  g*Jacobian error<5.14e-15 B0, g*curl<3.15e-16 B0. Floating-point errors
  are separate; observed map differences are below numerical comparison scale.
- Full-map, nonlinear, derivative, join, integral and bend-sign checks pass.
  The initial negative control was not inaccurate enough for its guessed
  contrast threshold; it was strengthened, not the accuracy budgets relaxed.
- Production C++ and numerical baselines are unchanged. No native test directory,
  commit, push or remote issue comment was created.

The OPALX checkout is now on codex/pr703-restore-ffa, not the branch recorded
at the original archive capture below. This study did not switch/reset it.
Future native implementation belongs on the designated issue551 branch.

Next: obtain the external common-species full-map reference, finalize native
input/default/legacy semantics and assess physical acceptance before a C++ port.
The earlier next-work item to establish a provisional numerical aperture/support
contract is now completed for the stated initial scope. General overlap,
finite-angle physics and production selection remain open.

## Original archive state (1 December)

Goal: clarify SBEND fringe geometry and FINT, validate a consistent replacement
before changing production OPALX.

Implementation branch designated by Andreas:
551-clarify-and-validate-sbend-convention.
Remote head verified on 1 December 2026:
89288ced694b96d0f50e71c69469f49ae57264e3.
The existing OPALX checkout remains on 2d5-performance-optim-2 with unrelated
changes; it was not switched or reset. Future production work belongs on the
designated issue branch in a suitable checkout.

## Findings and decisions

- The R34 discrepancy was endpoint/frame mismatch; it is resolved.
- Eremey reports COSY FR 2.5 agreement for the on-momentum vertical block at
  three gaps. Our reference-aligned candidate R43 agrees with his COSY value
  within 2.2e-14 /m. The earlier FR 3 discrepancy is resolved in this scope.
- Proposed convention: full gap g=2 HGAP; FINT is the TOTAL per-edge integral;
  a profile supplies its fringe dynamics, without an extra FINT kick. Fixed
  profiles derive/report their integral and reject inconsistent explicit FINT.
  Eremey agrees with this proposal. Production semantics are not changed.
- Existing additive half-gap FINT behavior and default .5 need explicit legacy
  migration; legacy FINT=0 and total FINT=0 have different meanings.
- Current production arc derivatives and Bx-only added correction are not a
  consistent vacuum field. A standalone exact analytic dipole candidate has
  been derived and tested; it is not compiled into or used by OPALX.
- Candidate Maxwell identities, potential/Jacobian checks, internal full 6x6,
  bend-sign/tilted-plane checks and nonlinear convergence pass in the documented
  domain. These do not establish physical validity of all production configurations.
- Default analytic poles at |y|/g=.52517 lie near the physical half-gap .5g.
  Fitting total FINT=.1 by narrowing the profile puts poles inside the aperture.
  Strong-overlap superposition can reverse the body field. These remain limitations.

## Next work

1. Archive Eremey's new FR 2.5 decks, outputs and reference states when available.
   They have not been supplied locally; current COSY evidence is his comment
   plus our local R43/frame reconciliation.
2. Define candidate aperture/pole margins, horizontal domain, overlap rejection
   and smooth support/tail treatment.
3. Establish an external full 6x6 benchmark with matched species, variables,
   reference trajectories and sections; validate finite face-angle conventions,
   both edges and hard-edge effects.
4. Specify the profile/total-FINT contract and default/legacy migration.
5. Then implement an opt-in native model on the designated branch, with common
   host/device/reference/bunch evaluation, supported multipoles, MPI checks,
   documentation and independently justified references.

No production source, baseline, manual or GitHub comment was changed by archiving.
No commits or pushes were made. Existing unrelated changes in both repositories
were preserved. The documents repository's full validator already reports
unrelated failures; verify-archive.py checks this archive independently.

The chat is already a Codex chat under project opalx. The latest user request to
move it there therefore requires no project change.
