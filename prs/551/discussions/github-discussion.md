# OPALX issue #551 — GitHub discussion snapshot

Captured 1 December 2026. The raw API snapshots retain ids, authors, timestamps and URLs. Edited comments reflect their state at capture; earlier draft text is retained in the chat archive.

## Clarify and validate the native SBEND FINT full-gap versus half-gap convention

Issue: https://github.com/OPALX-project/OPALX/issues/551
Author: aaadelmann; created: 2026-09-05T18:30:03Z; updated: 2026-11-30T19:40:11Z

# SBEND FINT Definition

Follow-up to OPALX #546 and #550; deliberately separate from numerical
map validation, nominal geometry, and closed-orbit finding.

For zero pole-face angle and curvature $h=1/\rho$, the CAS/MAD-X full-gap
convention $g=2\,\mathrm{HGAP}$ gives

$$
\psi_{\mathrm{CAS}}=h(2\,\mathrm{HGAP})\,\mathrm{FINT},
\qquad k_y=h\tan\psi_{\mathrm{CAS}}.
$$

The current native path doubles HGAP into the stored gap, but
`SBend::makeFieldInputs` passes half of that gap to
`BendFieldModel::edgeVerticalKickCoefficient`. At zero pole-face angle this gives

$$
\psi_{\mathrm{native}}=h\,\mathrm{HGAP}\,\mathrm{FINT}.
$$

At $\rho=2$ m, HGAP=0.1 m, FINT=0.1 these angles are 0.010 and 0.005 rad.
The Enge envelope already creates distributed fringe focusing and its shape
does not depend on FINT. FINT modifies an additional off-axis field term.
Simply doubling this term does not establish model equivalence and could
double-count part of the focusing.

Acceptance criteria:

- Specify gap conventions, signs, units, and the physical meaning of FINT.
- Integrate the vertical response through each native fringe and compare with
  a convention-matched edge model; assess distributed focusing/double counting.
- Cover the hard-edge limit, both edges, and the full 6x6 fixed-geometry map.
- Change physics documentation, model and reference expectations together if
  a model change is required. Do not silently regenerate numerical baselines.
- Preserve the distinction between nominal body length, field support and
  actual path length; no closed-orbit solver is required for this issue.

Sources:

- [CERN CAS tracking lecture](https://indico.cern.ch/event/1462429/contributions/6157280/attachments/2937404/5159798/Numerical_methods_tracking-2.pdf).
- [MAD-X element manual](https://github.com/MethodicalAcceleratorDesign/MAD-X-User-Manual/blob/master/elements.tex).
- [OPALX fringe DBA discussion](https://github.com/OPALX-project/opalx-manual/blob/main/physics/map-3-fringe-dba.qmd#map3-cas-edge).


## Comment 7063673086 — evvaletov

URL: https://github.com/OPALX-project/OPALX/issues/551#issuecomment-7063673086
Created: 2026-11-21T13:54:32Z; updated: 2026-11-21T13:54:32Z

I am a beam physicist at Michigan State University and also work with PSI. I built master c20fbbdce (OpenMP, Release) and ran the example from this issue (rho = 2 m, HGAP = 0.1 m) as a 30-degree sector bend (E1 = E2 = 0) between 1 m drifts, with the map options and beam of lin-map-3 in the #550 examples. I compared R21 and R43, which the drifts leave unchanged, with MAD-X 5.04.01 and COSY INFINITY 10.2, both run with a proton at the momentum of the OPALX electron beam.

The runs confirm the half-gap factor: in OPALX, FINT = 0.1 raises R43 by 5.031e-3 1/m, against 5.007e-3 for the half-gap thin edge and 1.003e-2 for the full-gap one.

| Source (HGAP = 0.1 m) | R21 [1/m] | R43 [1/m] |
|---|---|---|
| MAD-X, FINT = 0.1 (thin edge, psi = h (2 HGAP) FINT) | -0.250000 | 1.002652e-2 |
| Analytic thin edge, psi = h HGAP FINT, FINT = 0.1 | -0.250000 | 5.006587e-3 |
| COSY INFINITY, Enge fringe (FR 3) | -0.250000 | 3.733436e-2 |
| OPALX, FINT = 0 (Enge profile only) | -0.225375 | 1.002460e-2 |
| OPALX, FINT = 0.1 | -0.225375 | 1.505518e-2 |

Proposed tests:

- Unit test: once the convention is agreed, I would add an expectation on the off-midplane fringe B_x returned by `SBend::apply`; the half gap enters through `SBend::makeFieldInputs` (`SBend.cpp:246-250`).
- regression-tests-x: I would add this case in the format of the lin-map cases of the #550 examples (`reference/map.json`, `check_map.py`), parked in `disabledTests/` like lin-map-6. Its reference (MAD-X, or an integration of the agreed field model) depends on the answers to the questions below. The hard-edge limit is covered by lin-map-3 of the same examples, which passes at c20fbbdce.

In this example the OPALX Enge profile alone (FINT = 0) gives the R43 of a full-gap thin edge with FINT = 0.100, and setting FINT = 0.1 raises that equivalent value to 0.150, so the two contributions add. The R43 agreement between the MAD-X row (FINT = 0.1) and the OPALX FINT = 0 row is a coincidence. The default dipole fringe of COSY INFINITY has the same six coefficients and full-gap scaling as `BendFieldModel::engeProfile`; it matches a full-gap thin edge with FINT = 0.3695, the profile's fringe integral, to within 0.04%. OPALX also gives R21 = -0.225375 at either FINT; inside the body it evaluates the profile at the design arc length (`Geometry.h:199-206`). A SciPy reimplementation of the `bendField` model reproduces both OPALX rows to six figures. With the profile evaluated at the distance normal to the face (FINT = 0), it gives R21 = -0.25000 and an R43 1.6% above COSY INFINITY, so the arc-length evaluation accounts for the R21 and R43 differences.

Which convention should the tests pin? (a) FINT is the total fringe integral with g = 2 HGAP, as in MAD-X, and the Enge contribution is counted in it. (b) FINT is an extra term on top of the Enge profile; if so, does psi take HGAP or 2 HGAP? And is it intended that the profile follows the design arc length inside the body? I can attach the decks, outputs and scripts.


## Comment 7070974973 — aaadelmann

URL: https://github.com/OPALX-project/OPALX/issues/551#issuecomment-7070974973
Created: 2026-11-21T23:35:33Z; updated: 2026-11-21T23:35:33Z

Thank you for this detailed comparison. It highlights two issues we need to resolve: whether FINT represents the total fringe integral or an additional correction on top of the Enge profile, including the HGAP versus full-gap scaling; and whether the fringe profile should use design arc length or distance normal to the pole face.

Could you attach the  decks, their outputs, and the scripts? We would like to reproduce both OPALX rows and the geometry comparison before deciding on the convention and the reference expectations for the tests.

## Comment 7175392152 — evvaletov

URL: https://github.com/OPALX-project/OPALX/issues/551#issuecomment-7175392152
Created: 2026-11-25T21:40:30Z; updated: 2026-11-25T21:40:30Z

Thanks, Andreas. I have prepared [opalx-551-reproduction.zip](https://raw.githubusercontent.com/evvaletov/OPALX/6d9d223f870a57adeda3a2bc70582839c09413a3/issue-reproductions/551/opalx-551-reproduction.zip) with the decks, saved outputs and scripts used for the comparison. The README gives the OPALX revision, run commands and the mapping from the table rows to their input files.

A-fint0 and A-fint0p1 are the two OPALX cases from my earlier comment. The Python tracker in analytic/track_field_model.py includes both the arc-length and pole-face-normal geometries. The six-figure agreement reported in my earlier comment is for R21 and R43 in arc mode. The full comparison table also shows differences in other entries: for A-fint0 in arc mode, the tracker gives R34 = 1.04488 m, compared with 1.04708 m from OPALX. The bundle also contains the MAD-X and COSY INFINITY reference decks and outputs.


## Comment 7209398618 — aaadelmann

URL: https://github.com/OPALX-project/OPALX/issues/551#issuecomment-7209398618
Created: 2026-11-27T03:57:00Z; updated: 2026-11-27T04:21:35Z

Thank you for providing the reproduction bundle and clarifying the limits of the six-figure agreement. We investigated the \(R_{34}\) difference using your Python field model unchanged.

The discrepancy comes from different output sections and frames. The Python tracker stops at the fixed design plane 1 m beyond the nominal exit face, whereas OPALX stops the reference at the requested accumulated path length and constructs the output plane perpendicular to its actual momentum. In case A, the reference reaches the fixed design plane 2.190446 mm before reaching OPALX’s endpoint.

Matching both the endpoint and output frame resolves the discrepancy. For A-fint0, Python then gives \(R_{34}=1.047079465990\) m, compared with \(1.047079465998\) m from OPALX. Matching the endpoint alone leaves approximately 0.519 μm; matching the frame removes that remainder. All four A/B fringe cases agree in \(R_{34}\) within \(10^{-11}\) m, with stable results under numerical refinement. The same field-free drift and frame transformation independently reproduces the change in the vertical block.

The difference already exists before applying \(D(-1)MD(-1)\), so drift subtraction is not its cause. We should also qualify “between nominal faces”: subtracting ideal drift matrices does not by itself establish those physical observation sections when fringe fields extend into the nominal drifts.

This resolves the \(R_{34}\) comparison without changing the field model, but leaves the original questions open:

- Should FINT represent the total fringe integral, including the Enge contribution, or an additional correction? If additional, should its angle use HGAP or the full gap \(2\,\mathrm{HGAP}\)?
- Should the native fringe use the current arc-based coordinates and field axes, or a consistent pole-face-normal construction? Your `perp` mode changes both, so its comparison does not isolate the profile argument alone.

More soon ... 


## Comment 7209626698 — aaadelmann

URL: https://github.com/OPALX-project/OPALX/issues/551#issuecomment-7209626698
Created: 2026-11-27T04:13:44Z; updated: 2026-11-27T04:23:47Z

Here we investigated the remaining FINT and fringe-geometry questions without changing the production field model.

The supplied Enge profile has the per-edge integral
$ K=\frac{1}{g}\int F(d)[1-F(d)]\,\mathrm{d}d =0.369458482966,\qquad g=2\,\mathrm{HGAP}. $
The current FINT input does not change this integral; it adds a separate \(B_x\) term.

Using the unchanged bundle fields and common fixed observation planes, a shrinking-gap sweep gives the following thin-edge-equivalent integrals inferred from \(R_{43}\):

| Full gap [m] | Arc geometry, FINT=0 | Face-normal geometry, FINT=0 |
|---|---:|---:|
| 0.2 | 0.099981 | 0.375399 |
| 0.02 | 0.095792 | 0.370032 |
| 0.002 | 0.095280 | 0.369510 |

The face-normal result approaches the profile integral, while the arc result approaches \(K-I_{\mathrm{inside}}\simeq0.095229\). Legacy FINT=0.1 adds approximately 0.05 to the equivalent integral. These are map diagnostics, not alternative definitions of the profile integral.

We also checked local field derivatives. The current curved-chart treatment omits metric factors needed for a consistent off-midplane extension, and the \(B_x\)-only FINT correction produces nonzero curl already on the midplane. Consequently, doubling that correction would not establish a consistent physical model. The face-normal experiment is a useful candidate, but its truncated field expansion also needs validation to its retained order.

Our proposal is to adopt **the full-gap, total-integral convention**: FINT denotes the total integral of one fringe, normalized by \(g=2\,\mathrm{HGAP}\), consistently with MAD-X. For native field tracking, the chosen profile should determine this integral and supply the fringe dynamics through one consistently derived magnetic field, without an additional FINT kick. A fixed profile would report its derived FINT; an explicitly supplied inconsistent value should be rejected. If prescribing FINT is supported, the profile parameter adjusted to achieve that total integral must be documented.

Existing behavior should remain explicitly available as a legacy model during migration. In particular, today’s FINT=0 means “disable the additional correction,” whereas a total integral of zero represents a hard-edge limit. The current default FINT=0.5 also needs an explicit migration policy.

Before changing the field model, we still need to:

- Match the reference trajectories, observation sections and variables in the external comparisons. COSY’s documented `FR 3` applies a midpoint symmetry adjustment absent from the Python tracker; `FR 2.5` would provide a closer unadjusted comparison. The remaining approximately 1.6% case-A difference is therefore not yet a field-model error estimate.
- Derive the off-midplane field consistently, preferably from a magnetic potential, and verify Maxwell residuals to the retained order, including joins, support boundaries and fringe overlap.
- Validate both edges and bend signs, finite pole-face angles, gap/curvature dependence, and the hard-edge limit, followed by the full \(6\times6\) map with matched species and coordinate conventions.

The numerical refinement and derivative checks support this proposal, but do not yet validate a replacement production field. Any eventual change should update the implementation, documentation and independently justified references together, without silently regenerating baselines.


## Comment 7289756288 — evvaletov

URL: https://github.com/OPALX-project/OPALX/issues/551#issuecomment-7289756288
Created: 2026-11-30T19:40:11Z; updated: 2026-11-30T19:40:11Z

Andreas, thank you for both investigations. I have reproduced the endpoint/frame correction with an independent first-order vertical variational integration. For A-fint0 I obtain R34 = 1.047079465999 m; matching the endpoint alone leaves an R34 residual of -0.519091 micrometres relative to OPALX. Across the four A/B cases, the matched R34 differs from the archived OPALX output by less than 7e-13 m. A field-free drift and frame transformation account for the change as well. I will replace “between nominal faces” with “after algebraic removal of the two nominal 1 m drifts”: that operation did not establish physical observation sections.

Your FR 2.5 suggestion also resolves the earlier COSY comparison. I reran COSY 10.2 with FR 2.5, checked its reference endpoint and direction, and compared the first-order vertical maps in the reference-aligned output frame after the corresponding algebraic drift removal. With ESET = 1e-13, the first-order vertical map agrees with the face-normal Python model across g = 0.2, 0.02 and 0.002 m; the largest absolute R34 difference is 8.4e-13 m. For the face-normal model with g = 0.2 m and FINT = 0, R43 is 0.037926812012819 m^-1 in COSY and 0.037926812012863 m^-1 in Python. FR 3 instead gives 0.037334361779046 m^-1. The earlier approximately 1.6% difference therefore does not establish a field-model error. This comparison concerns the on-momentum vertical block; the original proton/electron decks do not establish full 6x6 agreement.

I also reproduce K = 0.369458482966 and I_inside = 0.274229290195, the shrinking-gap results, and the approximately 0.05 additional equivalent integral from legacy FINT = 0.1. I agree with defining FINT as the total per-edge integral normalised by the full gap, with the profile supplying the dynamics, and with retaining explicitly selected legacy behaviour during migration. A fixed profile should report its derived integral and reject an inconsistent explicit FINT; any adjustable profile needs a documented parameterisation. FINT = 0 and the existing default 0.5 need explicit treatment in that migration.

The local derivative checks on my Python transcription also confirm the field-consistency concern. The additional Bx term produces nonzero curl on the midplane, and the arc construction lacks the curvilinear metric factors. For the straight face-normal field, the residual curl of the present truncation scales as y^2. Deriving the extension from a scalar potential supplies the missing cubic longitudinal term and removes that curl, but the truncated field then has an O(y^3) divergence; further terms are needed. This local derivation does not validate the joins, support boundaries or overlapping fringes.

These results resolve the endpoint/frame and COSY discrepancies for the vertical block. They do not yet validate a replacement production field. I would retain your remaining checks of both bend signs, finite pole-face angles, joins, support boundaries, overlap, the hard-edge limit and the full map with matched species and variables before changing the implementation or its reference expectations.

Best regards,
Eremey

