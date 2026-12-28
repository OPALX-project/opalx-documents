# Issue 551: FINT and fringe geometry — investigation and proposed convention

Status: proposal for review, not an implementation or an approved physics change.
No production field, parser, baseline, or manual files were changed.

Update 2026-12-01: Eremey's issue comment 7289756288 independently confirms the
endpoint/frame correction and reports FR 2.5 agreement for the on-momentum
vertical block. The formerly open ~1.6% COSY comparison below is resolved in
that scope. See ../issue551-maxwell-field-20261127/EREMEY-REPLY-20261201.md for
the reported evidence, local R43 reconciliation and revised next steps.

## Recommendation

For a new physical native bend model, use a smooth midplane field defined by
signed distances normal to explicitly placed effective pole-face planes, and
derive its off-midplane components consistently from a magnetic potential.
Use full gap `g = 2 HGAP`. Define FINT as the TOTAL dimensionless integral of
one fringe; a specified profile determines that value and already supplies
its fringe dynamics. Do not add an independent FINT kick to that same field.

Keep the current implementation as explicitly identified legacy behavior
during migration. The current FINT input is an additive half-gap correction,
not the total profile integral. Neither doubling it nor merely renaming it
produces the proposed physical model.

## Inputs and checks

- Bundle: `/Users/adelmann/Downloads/opalx-551-reproduction.zip`, extracted
  unchanged under the preceding `issue551-r34-20261127` investigation.
- All bundle SHA256SUMS pass before calculations. The prior R34 endpoint/frame
  discrepancy is resolved separately; see that investigation's REPORT.md.
- This study imports `analytic/track_field_model.py`'s field and Lorentz RHS
  unchanged. New variational equations independently calculate the vertical
  linear block. The reference starts on the incoming design ray. Both geometries
  are measured on the SAME fixed nominal upstream/downstream planes, with the
  SAME nominal axes and algebraic `D(-1) M D(-1)` subtraction. No symmetry
  adjustment or endpoint fit is made when comparing geometries.
- New computations are serial Python using `/Users/adelmann/.venv-h6`.
  The preceding task's one-/two-rank OPALX check remains applicable to the
  unchanged production code. No new OPALX, MAD-X or COSY binaries were run here.

## 1. Separate a defining integral from a fitted map quantity

For an isolated fringe with normalized normal-distance profile f(d), define

    g = 2 HGAP > 0,
    K_profile = (1/g) integral f(d) [1-f(d)] dd.

Here d is outward signed distance normal to the effective boundary: negative
inside, positive outside. K_profile is dimensionless and nonnegative for a
monotonic profile in [0,1]. It is a per-edge quantity, not the sum over a
finite magnet's two fringes. Strongly overlapping fringes need a separate
specification; do not arbitrarily split a combined envelope into edge integrals.

The supplied coefficients give:

    K_Enge    = 0.3694584829661687
    I_inside  = integral_{u<0} (1-f(u)) du = 0.2742292901949626
    I_outside = integral_{u>0} f(u) du     = 0.2742366322420519
    area offset relative to a step       = 0.0000073420470893 full gaps

Thus the profile's F(0)=0.3825 is NOT evidence that its effective boundary
should be moved to the 50% crossing: its integrated area is already nearly
centered. The small area offset is about 1.47 micrometres for case A.

The current FINT input changes none of these profile integrals. Its correction
is instead added through Bx. The parser default is FINT=0.5, so omitting it
currently adds a nonzero correction when HGAP>0. This default must be included
in any migration discussion.

For the external thin-edge reference, adopt the full-gap convention:

    psi = h_B g K_profile (1 + sin(E)^2) / cos(E)
    R21_edge = h_B tan(E)
    R43_edge = -h_B tan(E - psi).

This agrees with the MAD-X definition and implementation: its entrance/exit
correction is `2*h_k*hgap*fint`, followed by the face-angle factor. Sources:
[MAD-X element manual](https://raw.githubusercontent.com/MethodicalAcceleratorDesign/MAD-X-User-Manual/master/elements.tex),
[MAD-X twiss.f90, tmfrng and its callers](https://raw.githubusercontent.com/MethodicalAcceleratorDesign/MAD-X/master/src/twiss.f90).
The normal-distance profile integral is directly unambiguous at E=0; tilted
comparisons must use the same normal-profile/edge-angle convention and Jacobian,
not an integral along an arbitrarily tilted ray substituted without conversion.

Here h_B=q B0/p is the signed curvature set by actual body field and reference
rigidity, in inverse metres. It coincides with geometric ANGLE/L only when
the field and design rigidity match. Keep field curvature and geometric chart
curvature distinct, especially for explicit K0 or off-momentum comparisons.
E is in radians, using the MAD-X edge-angle signs. At E=0, positive K gives
positive R43 (vertical defocusing in y,y' coordinates), for either bend sign.

For diagnostic comparison ONLY, infer a thin-edge-equivalent K from R43 by
solving `R43 = 2k + L k^2` and `K_equivalent = atan(k/h)/(h*g)`.
This is not a measurement of the defining profile integral and cannot establish
full-map equality at finite gap.

## 2. Geometry changes the distributed response even with FINT=0

The new gap sweep holds radius=2 m and bend angle=30 degrees fixed, uses
identical fixed observation sections, and leaves the source field unchanged.
These are thin-edge-equivalent diagnostics from the distributed vertical map:

| Full gap g [m] | Arc, legacy FINT=0 | Face-normal, FINT=0 | Arc, legacy FINT=0.1 |
|---|---:|---:|---:|
| 0.2   | 0.099981019 | 0.375399069 | 0.149951909 |
| 0.02  | 0.095791524 | 0.370032278 | 0.145791238 |
| 0.002 | 0.095280169 | 0.369509574 | 0.145280166 |

The sweep supports the bundle's first-order estimates:

    K_equivalent_arc  -> K_Enge - I_inside = 0.0952291927712061
    K_equivalent_perp -> K_Enge             = 0.3694584829661687
    legacy FINT increment -> FINT/2.

The last relation follows numerically to 3.3e-9 in equivalent K at g=.002
for legacy FINT=.1. These limiting expressions are supported by the shrinking-gap
sweep; a full general derivation for arbitrary face angles is not claimed.

One could fit the arc vertical focusing in this limit with legacy
FINT approximately 2 I_inside = 0.54845858. That is NOT a valid general
conversion: it does not fix the changed horizontal response, field derivatives,
finite-gap transport, or reference trajectory. The reproduction's horizontal
R21 differs between arc and face-normal geometry but does not change when the
legacy FINT is varied. A vertical-only correction cannot repair that difference.

## 3. Local field consistency prevents a coefficient-only fix

In a straight face-normal patch the supplied dipole expansion is

    b_y = f - (y^2/2) f'',   b_s = y f',   b_x = 0,

where b=B/B0 and primes are physical normal-distance derivatives. This satisfies
the vacuum equations to its retained order; the residual curl from the displayed
truncation is O(y^2), not identically zero at finite y. A higher-order extension
needs the matching y^3 term in b_s and subsequent terms.

In the curved chart (x,y,s), the physical longitudinal metric is a=1+h_geom*x.
The current formula uses b_s=y*f_s without the metric. In a smooth entrance
patch at y=0, it produces

    curl(b)_x_local = (1 - 1/a) f_s.

For h=.5/m, g=.2 m, s=.1 m, x=.01 m this is 0.0236446867 /m analytically;
Cartesian finite differences give 0.0236446885 /m. This survives step refinement
and is present at y=0. At x=0 the curved field also gives

    curl(b)_y = -h_geom*y*f_s + O(y^3),

which scales linearly with y, unlike the planar truncation's quadratic curl.
These are leading-order consistency errors in the smooth patch, not support
cutoff artifacts. Tests were deliberately placed away from faces and switches.

A curved-profile model is not inherently impossible: from the same midplane
f(s), a consistent leading extension would use `b_s = y*f_s/a` and
`b_y = f - y^2*f_ss/(2*a^2)`, plus the higher-order companion components.
Such a model still has radial isofield contours and is physically different
from planar effective boundaries. The current piecewise straight/curved chart
and its joins would also need a smooth global field definition.

Separately, adding only `b_x = C*f_s*y` gives, already in a planar patch,

    curl(b)_s = -C*f_s at y=0.

For g=.2, legacy FINT=.1 near s=.1, this is -0.0237636872 /m, reproduced
numerically. A physical quadrupole-like Bx term requires companion By and
longitudinal components; adding those would also change the other dynamics.
Therefore the current Bx-only FINT term is an effective prescription, not a
self-contained vacuum magnetic field. Multiplying it by two does not change
that fact. A determinant/symplecticity diagnostic on one linear map does not
establish a valid vacuum field.

For a general smooth midplane field b(x,z), a consistent construction starts
from the scalar expansion

    Phi/B0 = y*b(x,z) - (y^3/6)*Laplacian_xz b(x,z) + ...,
    B = grad(Phi).

This gives transverse components y*grad_xz(b) at first order and the required
quadratic correction to By. Derivatives and basis transformations then follow
from one field, rather than independently selecting formulas. This is the
standard potential approach; our residuals above are a direct derivation and
numerical check on the bundle, not a claim from an external benchmark.
Background: [Muratori, Jones and Wolski, PRSTAB 18, 064001 (2015)](https://doi.org/10.1103/PhysRevSTAB.18.064001).

## 4. COSY FR 3 is not the same launched-reference experiment

The supplied COSY deck uses FR 3. The COSY 10.2 manual documents an adjustment
that makes the reference cross the magnet's middle radial axis perpendicularly.
FR 2.5 omits this symmetry adjustment and integrates from outside the entrance
fringe to outside the exit fringe, including exterior drift adjustments.
The manual also defines the Enge argument by perpendicular distance to the
effective boundary and its scale by full aperture; the listed dipole coefficients
match the bundle. Its transverse momenta are normalized to reference momentum,
rather than defined as slopes.
Source: [COSY 10.2 Beam Physics Manual, sections 3.2.1 and 3.3](https://www.bmtdynamics.org/cosy/manual/COSYBeamMan102.pdf).

Consequently, the residual ~1.6% case-A difference between the unadjusted
face-normal tracker and saved FR 3 R43 is not yet a field-model error estimate.
Its attribution remains OPEN. Request or prepare FR 2.5 results, reference
offsets/directions and section definitions; convert variables before testing
equality. FR 3 results may also be used after explicitly matching its reference
adjustment. No COSY runtime/library is supplied in the bundle, so neither was
rerun or emulated here. No claim of exact COSY field equivalence is made.

For a full 6x6 comparison, also use matching particle species and momentum,
or explicitly convert longitudinal variables and velocities. The bundle's
electron/proton transverse-rigidity comparison does not make its longitudinal
maps directly interchangeable.

## 5. Proposed model and input contract

These are semantic choices for review, not new implemented keywords.

| Model role | FINT meaning | How focusing is obtained |
|---|---|---|
| New native explicit profile (recommended) | Total K of the chosen per-edge profile | Integrate one consistent magnetic field; no added FINT term |
| Effective edge reference | Total K, full gap | Apply the analytic edge map once; no distributed Enge contribution in that same reference |
| Explicit legacy behavior | Existing additive half-gap parameter | Preserve current field and defaults exactly for reproducibility |

The edge reference is a map-level comparator, not an existing replacement
tracking mode. Creating a production edge tracker would require separate work.

The recommended initial explicit-profile contract is:

1. HGAP is the physical half gap [m], g=2 HGAP is the profile normalization gap.
   The design body geometry/length, profile support and actual trajectory length
   remain distinct. SBEND L remains nominal design arc length.
2. Effective pole-face planes are geometric inputs; d is normal distance.
   The effective boundary is the equal-area step boundary, not the 50% point.
   State any deliberate measured-profile offset separately. Do not silently
   recalibrate B0 or shift the design geometry to force an outgoing design ray.
3. A fixed Enge coefficient set implies K=0.369458483 for this profile.
   Omitted FINT means derive/report K. An explicitly supplied FINT is a
   consistency constraint: reject a mismatch with a fixed supplied profile,
   rather than adding a second kick. Independent entrance/exit profiles have
   independent derived K values, even if current input support is symmetric.
4. A separate, explicitly requested profile-fitting option may use FINT as a
   TOTAL target integral. This is optional future work, not required to make the
   fixed-profile model consistent. It must say which profile parameter changes.
   One demonstrated family is

       f_target(d) = f0(d/(lambda*g) + delta0),
       lambda = K_target/K0,
       delta0 = integral [f0(u)-step(-u)] du.

   This stretches the physical fringe width while preserving the physical
   aperture and centering the effective boundary. K_target=.1 and .5 require
   lambda=.2706664067 and 1.3533320334. The numerical integrals hit their
   targets and zero area offset to better than 1e-10. This demonstrates
   feasibility, not uniqueness or equivalence of all profiles with that K.
   The support and integrator resolution must scale with lambda*g, not g alone.
5. FINT=0 as a TOTAL integral is a hard-edge limit, not a smooth positive-width
   fixed Enge profile with its correction disabled. A contradictory fixed-profile
   input must be rejected. Zero gap also uses an explicit hard-edge limit;
   the normalized integral is not evaluated by dividing by g=0. Do not silently
   broaden the current g=0 case to handle rotated faces without validating its
   geometric edge effects.
6. Use smooth global combination of the two faces with derivatives from the
   same potential, or reject configurations whose strong fringe overlap is
   outside the model's scope. Switching the minimum envelope/face axes while
   derivatives remain nonzero is not a generally smooth field definition.
7. Specify expansion order, valid aperture range and convergence tests. Neither
   this bundle's `perp` experiment nor the existing truncated RBEND profile is
   a demonstrated globally exact field. The existing RBEND profile route is a
   useful local precedent: it already rejects explicit FINT and derives fringe
   effects from the profile; it does not by itself validate the SBEND proposal.

FINT cannot simultaneously be an independent total integral, an arbitrary fixed
profile's integral and an extra kick amplitude. The contract must choose.

## 6. Compatibility and next decision

Do not switch existing decks silently. Retain exact legacy behavior under
an explicit model/version selection; introduce the new profile semantics
opt-in first. A later default change needs a versioned migration announcement.
Legacy FINT=0 means “no extra correction”; new total FINT=0 means a hard-edge
limit, so mechanical renaming/conversion is unsafe. The current default .5
must not silently become auto-derived .369458483 or a stretched profile.
Warn about ambiguous combinations at input validation, with the selected
model and effective K reported in output.

This investigation leaves the production model, reference expectations and
manuals unchanged. The next concrete review decision is whether to adopt the
fixed-profile/total-integral contract and explicit legacy preservation.

## 7. Acceptance work before a production change

- Agree on normal distances, face-angle signs, h_B versus h_geom, units,
  per-edge integral, origin and strength-calibration rules.
- Complete common-reference comparisons: fixed sections or identical
  path-endpoint/frame settings; compare individual edges and complete maps.
  Use COSY FR 2.5 as the closer unadjusted experiment, or match FR 3 explicitly.
- Derive a consistent potential field and test curl/divergence to retained
  order in global Cartesian coordinates, including smooth joins/supports.
  Verify quadrupole and higher components separately if supported.
- Test both bend signs and edges, gap/curvature sweeps, E=0, tilted/rectangular
  faces, mismatched K0, profile width, and near-overlap limits. SBEND currently
  rejects explicit E1/E2; RBEND accepts its constrained geometry. Do not imply
  the present E=0 bundle validates those untested extensions.
- Demand convergence toward the convention-matched thin-edge limit as g/rho
  shrinks, not exact equality of finite-width and thin maps at g=.2 m.
- Cover hard-edge/geometric edge effects and full 6x6 maps with matched
  species/variables; include dispersion, actual ray offsets, and path length.
  No closed-orbit solver is needed for this isolated open beamline problem.
- Repeat relevant single-/multi-rank and host/device checks for the eventual
  implementation. Update field model, input documentation and independently
  justified reference expectations together. Never fix this through looser
  tolerances or silently regenerated baselines.

## Numerical verification and remaining limits

Halving maximum path step from g/10 to g/20 changes R43 by at most
1.51e-11 /m and R34 by 3.67e-12 m in the nine-case variational sweep.
The independent variational and original finite-difference A-fint0 vertical
blocks agree within 4.66e-10 in their respective entry units. Analytic curl
predictions, numerical derivative refinement, O(y) versus O(y^2) scaling,
the two shrinking-gap limits and illustrative total-integral profile targets
all pass `verify_analysis.py`. No production tolerance was changed.

The full 6x6 field-model comparison, finite-angle validation, nonlinear
convergence and exact residual COSY comparison remain outstanding. This is
enough to reject a coefficient-only interpretation and propose a coherent
contract; it is not validation of a replacement production field model.

Reproduce from `/Users/adelmann/git/opalx`:

```sh
~/.venv-h6/bin/python output/issue551-fringe-convention-20261127/analyze_convention.py
~/.venv-h6/bin/python output/issue551-fringe-convention-20261127/analyze_convention.py --divisor 20 --tag refined
~/.venv-h6/bin/python output/issue551-fringe-convention-20261127/verify_analysis.py
```

Numerical artifacts: `integrals.json`, `geometry_sweep_default.csv`,
`geometry_sweep_refined.csv`, `maxwell_residuals.csv`, `verification.json`.
All archived bundle originals and production sources remain unchanged.
