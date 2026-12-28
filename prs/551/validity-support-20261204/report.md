# A provisional validity and support specification for issue 551

## Outcome

The fixed-profile standalone dipole now has a tested numerical scope and a
finite-longitudinal-support approximation. The recommended approximation uses
a vector potential: it preserves zero magnetic divergence and introduces a
bounded, extremely small curl residual in remote fringe tails. The unmodified
analytic field remains the exact vacuum reference within its pole-free domain.

This study does not change production OPALX or its tolerances. The numerical
domain below is a conservative first-implementation scope, not measured magnet
acceptance. External full-map and physical finite-angle validation remain open.

## Proposed initial contract

| Quantity | Provisional requirement |
|---|---|
| Model | Pure-dipole SBEND; planar faces normal to the design ray at each edge; fixed supplied Enge coefficients |
| Gap and FINT | Full gap \(g=2\,\mathrm{HGAP}\); profile-derived total per-edge FINT \(K=0.369458482966\); no added FINT kick or width fitting |
| Vertical model domain | Every tracked state and field-evaluation query must remain within \(|y|\le0.45g\) |
| Horizontal domain | Declare a finite radial half-aperture \(a_x\); require the separation condition below |
| Supported sector geometry | The separation derivation covers \(0<|\theta|\le\pi/2\); numerical optics tests use the bundle's 30-degree, radius-2-m bend |
| Inner transition | Blend the tail defect to the uniform body field from \(d/g=-2.1\) to \(-2.35\) |
| Outer transition | Blend the fringe to zero from \(d/g=3.4\) to \(3.9\) |
| Construction | Differentiate a quintic-tapered vector potential, rather than multiplying field components by a taper |
| Smoothness | The potential is \(C^2\) and the resulting field is \(C^1\), including transition endpoints |
| Domain violation | Diagnose/reject an unsupported configuration or trajectory; do not enforce the domain by zeroing its magnetic field |

The physical half-gap remains \(0.5g\). The smaller \(0.45g\) domain is a
separate numerical restriction. A production interface must expose that
distinction and must not silently classify a model-validity failure as a
physical aperture loss.

## Aperture and pole margin

The default nearest Enge pole is at \(|y|/g=0.525170331319\). The proposed
domain leaves \(0.075170331319g\), or 14.3% of the pole height, between the
tracked region and the nearest singularity. It also contains the previously
validated nonlinear trajectories.

A dense normal-distance scan with local peak refinement gives:

| Maximum \(|y|/g\) | Peak single-face \(|B|/|B_0|\) | Peak \(g|f'|\) |
|---|---:|---:|
| 0.40 | 1.513 | 7.440 |
| 0.45 | 2.132 | 20.955 |
| 0.49 | 3.936 | 96.866 |
| 0.50 | 5.291 | 189.495 |

At the physical half-gap, the peak derivative is about nine times the value
at the proposed boundary. A simple Horner-roundoff estimate also grows by
roughly an order of magnitude. That estimate is illustrative, not a rigorous
bound on every floating-point operation or a GPU implementation.

For case A, launches through \(y_{\mathrm{in}}/g=0.425\) reach at most
0.443286 at accepted trajectory states and 0.443427 including solver field
queries. Both fit the proposed domain. A launch at 0.45 instead reaches
0.467942. An initial-amplitude check alone is therefore insufficient.

The domain choice is intentionally conservative. The bundle supplies no
measured field that would determine a unique physical safety margin.
Width fitting remains excluded: narrowing this profile to total FINT=0.1
would place a pole at \(|y|/g=0.142146\), inside both the physical gap and
the proposed domain.

## Horizontal aperture and fringe separation

Let \(\rho=1/|h_{\mathrm{geom}}|\) and let \(a_x<\rho\) be a symmetric radial
half-aperture around the design arc. The smallest available inward normal
distance at the magnet midpoint is
\[
 D_{\min}=(\rho-a_x)\sin(|\theta|/2).
\]
Requiring
\[
 D_{\min}>2.35g
\]
leaves a common flat-field core throughout that radial beam tube. For the
stated sector-angle range, this also prevents both fringe transitions from
being active simultaneously in the body. Direct geometric sampling checks
the criterion; the proof is recorded in bounds.md.

For the bundle's \(\rho=2\) m, \(\theta=30^\circ\), \(g=0.2\) m:

- With \(a_x=0.05\) m, the available depth is 0.504697 m versus the required
  0.470000 m, leaving 0.034697 m of normal-distance margin.
- The largest admitted full gap for that aperture is strictly below
  0.214764740 m.
- At \(g=0.2\) m, the horizontal half-aperture must be strictly below
  0.184059447 m.

This is an isolated-fringe admission rule, not a universal physical threshold.
For example, \(g=0.22\) m is rejected by this rule even though its midpoint
field may still be close to the body field. A more general overlapping-fringe
model needs separate validation. The two-face superposition remains a local
beam-tube model; it must not be used unconditionally outside that domain.

## Support construction and error bounds

A nontrivial analytic vacuum field cannot also be abruptly terminated without
changing its equations at the boundary. We compared two potential constructions.

For one face, write the exact field as a uniform baseline \(b\in\{0,1\}\)
plus a tail defect \(\delta f=f-b\). Let \(Q\) be its scalar potential and
\(H\) its tangential vector-potential component. With a normal-distance taper
\(\chi\), the scalar construction gives
\[
 B_y/B_0=b+\chi\operatorname{Re}\delta f,\qquad
 B_n/B_0=\chi\operatorname{Im}\delta f+\chi'Q.
\]
It preserves curl but leaves
\[
 \nabla\cdot(\mathbf B/B_0)
 =2\chi'\operatorname{Im}\delta f+\chi''Q.
\]
The vector construction instead gives
\[
 B_y/B_0=b+\chi\operatorname{Re}\delta f+\chi'H,\qquad
 B_n/B_0=\chi\operatorname{Im}\delta f.
\]
It preserves divergence and has a face-tangent curl residual
\[
 [\nabla\times(\mathbf B/B_0)]_t
 =-2\chi'\operatorname{Re}\delta f-\chi''H.
\]
Primes here are derivatives with respect to physical normal distance. The
derivation and stable primitives are given in bounds.md. The extra derivative
terms are essential; multiplying the original field by \(\chi\) is not the
same construction.

Each potential defect must be anchored to its asymptotic baseline before
tapering. An arbitrary gauge constant would introduce an artificial field
through \(\chi'\) and invalidate the tail estimate.

For the fixed coefficients, polynomial bounds apply over the entire
\(|y|\le0.5g\) strip, wider than the proposed tracking domain. They include
the transition regions and the omitted tails extending to infinity.
Combining both faces conservatively gives:

| Quantity | Analytic bound for the vector construction |
|---|---:|
| \(\|\Delta\mathbf B\|/|B_0|\) | \(2.45\times10^{-17}\) |
| \(g\|\Delta\nabla(\mathbf B/B_0)\|_F\) | \(5.14\times10^{-15}\) |
| \(g\|\nabla\times(\mathbf B/B_0)\|\) | \(3.15\times10^{-16}\) |
| \(\nabla\cdot\mathbf B\) | Zero in exact arithmetic |

These bounds concern the analytic support approximation. They do not include
all floating-point roundoff; the calculated field difference can be smaller
than what a direct subtraction of two unit-size double values can resolve.
The implementation tests therefore also evaluate stable tail-difference
expressions. Primitive quadrature at 32 and 64 nodes agrees well below the
quoted bounds.

In the admitted local tube, the constructed field is exactly zero beyond the
outer transition once the opposite face is in its uniform-body branch.
A future field selector can stop evaluating there without an additional
field jump. It must use containment consistent with the face geometry and
must not introduce an independent transverse aperture mask into the field.
The current production selection paths have not been changed or validated
against this contract.

The quintic transition is a practical first choice for linear-map tracking.
It is not infinitely differentiable. If future applications require higher
field derivatives, a higher-order or \(C^\infty\) potential transition needs
its own bounds and checks.

## Numerical validation

Tests compare both constructions with the unchanged analytic reference at
the same physical planes and coordinate conventions used in the standalone
bundle investigation. The radius and bend angle remain fixed. All numerical
maximum-entry comparisons scale length coordinates by 1 m and normalized
momenta by one.

For full gaps 0.2, 0.02 and 0.002 m, the largest full \(6\times6\) map
difference is \(1.25\times10^{-14}\). The largest step-refinement difference
is \(1.66\times10^{-12}\), so the support-map differences are below the
numerical comparison floor. They are not measurements of a physical
\(10^{-14}\) accuracy. Analytic field bounds supply the separate omission
estimate.

Nonlinear launches through \(y_{\mathrm{in}}/g=0.425\) differ from the analytic
reference by at most \(1.78\times10^{-15}\) in the stated normalization;
step refinement changes them by at most \(2.80\times10^{-13}\).
The modified model reproduces \(K=0.369458482966169\) and the effective-boundary
area offset within the quadrature accuracy. Both bend signs give mirrored
maps. Independent Cartesian differences verify the potential-derived
Jacobians in a deliberately enlarged-tail control, where errors cannot hide
under roundoff. Transition endpoints pass value and first-derivative checks.

A loose support control produces a map error of \(1.71\times10^{-4}\).
Thus negligible errors in the recommended tails are not merely a consequence
of checking a quantity that is insensitive to all support changes.

The initial run stopped at a negative-control assertion: a milder loose
transition changed the map by \(7.06\times10^{-8}\), rather than the
assumed \(>10^{-6}\). All recommended-support checks had passed. We retained
that run, strengthened only the deliberately inaccurate control, and reran
the study successfully. The initial control started at inward/outward distances
1.4g and 2.2g; the stronger control uses 1.0g and 1.5g. No accuracy budget or
production tolerance was loosened.

![Scope and map checks](scope-figure.png)

*Figure 1.* (a) Peak single-fringe field and derivative from a dense scan and
local refinement, showing growth toward the default analytic pole at
\(|y|/g=0.52517\). The proposed model domain is distinct from the physical
half-gap. (b) Supported versus exact full maps at the three bundle-related
gaps. Observed differences are below the step-refinement scale. The acceptance
line is a new standalone-study budget, not a modified production tolerance.

## What this resolves

The study supplies a reproducible, conservative admission rule and a
divergence-preserving finite-support approximation for the initial fixed-profile
dipole scope. The recommended parameters pass the declared numerical budgets.
It does not establish physical field accuracy near real pole surfaces.

Production integration still needs the external common-species full-map
benchmark, explicit input and legacy/default semantics, and validation of actual
host/device field selection, tracking and MPI behavior. Finite pole-face-angle
physics, adjustable profiles, multipoles and strong overlap remain outside this
initial scope. Exact source-free consistency throughout the support transition
is not claimed: the curl residual is bounded rather than identically zero.

Run study.py and verify-study.py with the OPALX Python environment.
All data, proof coefficients, acceptance budgets and outputs are saved alongside
this report. The original bundle and earlier snapshots remain unchanged.
