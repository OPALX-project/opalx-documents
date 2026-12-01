# A Maxwell-consistent face-normal fringe field for issue 551

## Result and scope

An analytic continuation of each supplied Enge profile gives a magnetic field
that satisfies both vacuum Maxwell equations exactly within its analytic
domain. Linear superposition combines the entrance and exit fields without a
minimum-envelope switch, a change of field basis, or a hard support cutoff.
The construction reproduces the reproduction bundle's face-normal linear maps,
and its nonlinear trajectories provide a reference for the truncated expansion.

This is a standalone candidate for the isolated dipole benchmark. It is not a
validated model of an entire magnet and has not been added to production OPALX.
Its finite aperture, complex singularities and strong-overlap limitations are
part of the result. No numerical baseline or production manual was changed.

Update, 1 December 2026: Eremey independently confirms the endpoint/frame
correction and reports agreement with COSY FR 2.5 for the on-momentum vertical
block. Our reference-aligned candidate R43 agrees with his reported COSY value
within \(2.2\times10^{-14}\,\mathrm m^{-1}\). The formerly open ~1.6% vertical
comparison is resolved. See EREMEY-REPLY-20261201.md for evidence and next steps.

The analytic-continuation construction is established dipole-fringe theory;
see Muratori, Jones and Wolski, *Physical Review ST Accelerators and Beams*
18, 064001 (2015), section II, especially equations (9), (10) and (13).
This study supplies the two-face construction, independent integration,
bundle comparisons and domain checks for issue 551.
[Primary reference](https://doi.org/10.1103/PhysRevSTAB.18.064001).

## Single planar fringe

A planar effective boundary defines an outward unit normal \(\mathbf n\).
The vertical unit vector \(\mathbf e_y\) is perpendicular to that normal.
Let \(d=\mathbf n\cdot(\mathbf r-\mathbf r_f)\) denote signed normal distance
from the boundary; \(d<0\) lies inside the magnet. The third direction,
tangent to the face in the bend plane, has no field dependence in this
single-fringe model.

With full gap \(g=2\,\mathrm{HGAP}>0\), use the supplied polynomial
\[
 P(u)=\sum_{j=0}^{5}c_j u^j,\qquad
 c=(0.478959,\ 1.911289,\ -1.185953,\ 1.630554,\ -1.082657,\ 0.318111).
\]
Extend the real profile to the complex coordinate \(w=d+i y\):
\[
 f_g(w)=\frac{1}{1+\exp P(w/g)}.
\]
The normalized magnetic field of one fringe is
\[
 \mathbf b_f=\frac{\mathbf B_f}{B_0}
 =\operatorname{Re}f_g(d+i y)\,\mathbf e_y
  +\operatorname{Im}f_g(d+i y)\,\mathbf n.
\]
Here \(B_0\) is the signed body-field amplitude. At \(y=0\), the field has
exactly the specified real midplane profile.

The Cauchy–Riemann equations prove the vacuum identities directly:
\[
 \nabla\cdot\mathbf b_f
 =\partial_y\operatorname{Re}f_g+\partial_d\operatorname{Im}f_g
 =-\operatorname{Im}f'_g+\operatorname{Im}f'_g=0,
\]
\[
 \partial_d(\mathbf b_f\cdot\mathbf e_y)
 -\partial_y(\mathbf b_f\cdot\mathbf n)
 =\operatorname{Re}f'_g-\operatorname{Re}f'_g=0.
\]
All other curl components vanish because the field is independent of the
face-tangent coordinate. These identities hold wherever \(f_g\) is analytic.

The same field follows from a scalar potential. Choose its sign so that
\(\mathbf B=\nabla\Phi\), and let \(A'_g(w)=f_g(w)\). Then
\[
 \frac{\Phi_f}{B_0}=\operatorname{Im} A_g(d+i y)
 =\int_0^y\operatorname{Re}f_g(d+i\eta)\,d\eta
\]
up to a constant. A conventional potential defined by
\(\mathbf B=-\nabla V\) is simply \(V=-\Phi\).

The expansion about the midplane makes contact with the bundle:
\[
 \begin{aligned}
 b_y&=f_g(d)-\frac{y^2}{2}f_g''(d)
          +\frac{y^4}{24}f_g^{(4)}(d)-\cdots,\\
 b_n&=y f_g'(d)-\frac{y^3}{6}f_g'''(d)
          +\frac{y^5}{120}f_g^{(5)}(d)-\cdots.
 \end{aligned}
\]
The bundle retains the quadratic term in \(b_y\) and the linear term in
\(b_n\). Its near-axis dynamics therefore agree with the analytic field,
but its nonlinear dynamics omit the displayed companion terms.

For comparison, truncating the scalar potential after \(y^{2N+1}\) gives
\[
 \frac{\Phi_{f,N}}{B_0}
 =\sum_{j=0}^{N}\frac{(-1)^j y^{2j+1}}{(2j+1)!}f_g^{(2j)}(d).
\]
Its gradient keeps \(b_y\) through \(y^{2N}\) and \(b_n\) through
\(y^{2N+1}\). Curl vanishes for this paired truncation, while the remaining
divergence is of order \(y^{2N+1}\). The analytic continuation removes both
truncation residuals within its pole-free domain. No finite Taylor order is
assumed to be adequate over the whole physical aperture.

## Two planar faces

Let \(d_{\mathrm{in}}\) and \(d_{\mathrm{out}}\) denote outward distances
from the entrance and exit boundaries. Combine the fields as
\[
 \begin{aligned}
 \frac{\mathbf B}{B_0}
 &=\left[\operatorname{Re} f_g(d_{\mathrm{in}}+i y)
        +\operatorname{Re} f_g(d_{\mathrm{out}}+i y)-1\right]\mathbf e_y\\
 &\quad+\operatorname{Im} f_g(d_{\mathrm{in}}+i y)\,\mathbf n_{\mathrm{in}}
       +\operatorname{Im} f_g(d_{\mathrm{out}}+i y)\,\mathbf n_{\mathrm{out}}.
 \end{aligned}
\]
The subtraction removes one copy of the body field. The corresponding
potential is
\[
 \frac{\Phi}{B_0}
 =\operatorname{Im} A_g(d_{\mathrm{in}}+i y)
  +\operatorname{Im} A_g(d_{\mathrm{out}}+i y)-y.
\]
Because the vacuum equations are linear, the combined field satisfies them
where both terms are analytic. Different per-face profiles or widths can be
used without changing this argument.

For the bundle's sector geometry, the outward normals and exit position are
\[
 \mathbf n_{\mathrm{in}}=(0,0,-1),\qquad
 \mathbf n_{\mathrm{out}}=(-\sin\theta,0,\cos\theta),\qquad
 \mathbf r_{\mathrm{out}}
 =\left(\frac{\cos\theta-1}{h_{\mathrm{geom}}},0,
              \frac{\sin\theta}{h_{\mathrm{geom}}}\right).
\]
The reference dimensions remain \(\theta=\pi/6\),
\(h_{\mathrm{geom}}=0.5\,\mathrm m^{-1}\) and
\(L=\theta/h_{\mathrm{geom}}\). There is no automatic strength calibration,
boundary recentering or symmetry adjustment. The original coefficients are
retained so that the bundle comparison remains direct.

When fringes are well separated, the distant profile is saturated at one
and the construction reduces to the relevant single fringe. In the A and B
examples the linear coefficients agree with the bundle's face-normal model
to numerical accuracy. The new expression also remains differentiable across
the middle of the magnet and the old nominal support boundaries.

This superposition is a local beam-aperture model. It is not a globally
localized solution: far outside both planar half-spaces, its midplane value
can approach \(-B_0\). Strong overlap can also invalidate the intended
positive-body-field interpretation. At the design midpoint,
\(B_y/B_0\) is 1.000000 for \(g=0.2\) m, 0.958390 for \(g=0.6\) m and
\(-0.052193\) for \(g=3\) m. The last configuration is excluded as a model
of this bend despite satisfying Maxwell's equations.

An eventual implementation must define its horizontal and vertical validity
domain and reject unsuitable geometry or profiles. Abruptly multiplying this
field by a support or aperture indicator would destroy the exact vacuum
identities at that boundary. Tracking apertures and field approximation
domains must be handled explicitly.

## FINT and the analytic domain

The isolated per-edge midplane integral remains
\[
 K=\frac1g\int_{-\infty}^{\infty}f_g(d)[1-f_g(d)]\,dd
  =0.3694584829661687.
\]
No separate FINT kick is added. The full-gap, total-integral convention
proposed in the preceding investigation therefore applies directly.

Analyticity imposes a second requirement beyond this integral. The poles obey
\[
 P(w/g)=(2k+1)i\pi,\qquad k\in\mathbb Z.
\]
For the supplied coefficients, the nearest poles are
\[
 \frac{w}{g}=-0.689292646619
                  \ \mathbin{\pm}\ 0.525170331319\,i.
\]
A bounded polynomial-root search checks every possible branch within
\(|\operatorname{Im}(w/g)|\le0.55\). A Cauchy bound on the real roots of
\(\operatorname{Re}P(x+i y)\) bounds \(|x|\); that in turn bounds
\(|\operatorname{Im}P|\), leaving branches \(k=-3756,\ldots,3755\).
The two roots above are the only poles in that strip. This is numerical
root certification using conservative branch bounds, not interval arithmetic.
The smallest polynomial residual is approximately \(2.6\times10^{-15}\).

The default physical half-gap is \(y/g=0.5\), only slightly inside this
analytic boundary. The field has a substantial off-midplane overshoot near
the pole location; absence of a pole inside the aperture does not establish
agreement with a real iron boundary.

The earlier illustrative total-FINT profile stretch requires an additional
constraint. Scaling the profile width by
\(\lambda=K_{\mathrm{target}}/K_0\) moves its pole to
\(|y|/g=0.525170331319\,\lambda\), while the physical aperture stays fixed.
For total FINT=0.1 this is only 0.142145966470, inside the half-gap.
Consequently that profile family cannot serve as a regular vacuum field
throughout the original physical aperture for this target. It is admissible
only in a narrower local domain. This corrects the scope of the preceding
quadrature-only feasibility check: matching FINT and effective boundary area
does not suffice to validate an off-midplane field.

![Field and nonlinear convergence](validation_figure.png)

*Figure 1.* (a) Exact single-fringe vertical field for the bundle coefficients
at four vertical offsets. The large response at \(y/g=0.49\) reflects proximity
to a complex pole. (b) Error in the final vertical position relative to the
analytic field for case A, \(g=0.2\) m, radius 2 m and bend angle 30 degrees,
with 1 m upstream/downstream nominal drifts and common fixed observation
planes. The bundle truncation retains \(b_y\) through \(y^2\) and \(b_n\)
through \(y\). Potential order \(N\) is defined above. The plotted lower
floor is \(10^{-16}\) m; values at that scale are numerical roundoff.

## Linear-map validation

The reference and perturbed trajectories use the relativistic Lorentz
equations with path length \(\ell\) as independent variable. Let
\(\mathbf k=\mathbf p/p_0\), \(\kappa=|\mathbf k|\),
\(\mathbf u=\mathbf k/\kappa\) and \(\tau=\beta_0c\,t\). Then
\[
 \frac{d\mathbf r}{d\ell}=\mathbf u,\qquad
 \frac{d\mathbf k}{d\ell}=h_B\,\mathbf u\times\mathbf b,\qquad
 \frac{d\tau}{d\ell}
 =\frac{\sqrt{1+a^2\kappa^2}}{\kappa\sqrt{1+a^2}},
 \quad a=\frac{p_0}{mc}.
\]
The field curvature \(h_B=qB_0/p_0\) is separate from the geometric
curvature. The default uses the bundle electron momentum
\(a=490.23677597553325\). A separate test uses
\(h_B=0.55\,\mathrm m^{-1}\) with unchanged geometry.

The analytic field Jacobian drives the seven-state variational equations.
For a common observation plane with unit normal \(\mathbf n_s\), the
arrival-section sensitivity is
\[
 T_{\mathrm{section}}
 =T-\frac{\mathbf F\,(\mathbf n_s^\mathsf T T_{\mathbf r})}
              {\mathbf n_s\cdot\mathbf F_{\mathbf r}}.
\]
Here \(\mathbf F\) is the trajectory right-hand side. This correction permits
each shadow ray to arrive at its own path length and time on the same plane;
it does not stop all rays at a common individual path length.

Maps are recorded both in the OPALX-style variables
\((x,x',y,y',\zeta,\delta_p)\) and in the canonical variables
\((x,p_x/p_0,y,p_y/p_0,\zeta,\delta_E)\), with
\(\zeta=-\beta_0c(t-t_0)\) and
\(\delta_E=(E-E_0)/(\beta_0cp_0)\).
The energy and momentum deviations have the same first derivative at the
reference momentum. The canonical test uses planes where the magnetic
tails are negligible. No canonical claim is made for unconverted slopes
relative to a nonaligned reference.

For all geometry comparisons, the physical sections and nominal axes match
the bundle's fixed-plane experiment. The following entries use its same
algebraic \(D(-1)MD(-1)\) subtraction:

| Full gap [m] | \(R_{21}\) [m\(^{-1}\)] | \(R_{34}\) [m] | \(R_{43}\) [m\(^{-1}\)] |
|---|---:|---:|---:|
| 0.2 | -0.250000502807 | 1.047753257160 | 0.0379268374393 |
| 0.02 | -0.250000000049 | 1.047205930994 | 0.00370392436289 |
| 0.002 | -0.250000000000 | 1.047197636051 | 0.000369545336500 |

The largest absolute entry differences from the bundle's independent
finite-difference face-normal maps are \(2.7\times10^{-10}\) for case A
and \(3.1\times10^{-9}\) for case B. Each entry retains its stated units.
As the gap shrinks, the complete map approaches the archived hard-edge
map. Thin-edge-equivalent integrals inferred from \(R_{43}\) are 0.375399069,
0.370032278 and 0.369509574, approaching the profile's 0.369458483.

Halving the maximum path step from width/5 to width/10 changes no full-map
entry by more than \(1.7\times10^{-12}\) in its respective units.
Independent six-coordinate central differences at amplitudes \(10^{-5}\)
and \(5\times10^{-6}\) agree with the variational maps to
\(5.1\times10^{-10}\) and \(4.1\times10^{-10}\).
Numerical maximum-entry summaries equivalently scale all length coordinates
by 1 m and all normalized momentum coordinates by one.

The largest canonical symplectic residual is \(5.5\times10^{-13}\).
Reversing both geometric and field bend signs gives the expected mirrored
map exactly at the printed precision. A second section choice stops the
reference at nominal accumulated path length, then constructs its
momentum-normal plane; its canonical residual is \(7.6\times10^{-15}\).
Thus the endpoint distinction that caused the earlier \(R_{34}\) discrepancy
is retained explicitly rather than hidden in a drift correction.

Arbitrary tilted planar normals and the mismatched-strength case also pass
the local Maxwell and canonical-map tests. These tests establish consistency
of the construction, not MAD-X \(E_1/E_2\) sign conventions or a complete
finite-angle edge benchmark.

## Nonlinear and derivative validation

An 80-point field grid covers both fringes, the original support distances,
and vertical offsets through \(y/g=0.49\). The analytic Jacobian has normalized
curl and divergence residuals below \(7.2\times10^{-17}\). Independent
fourth-order Cartesian differences agree with the Jacobian within
\(6.6\times10^{-12}\), relative to the derivative scale, at the finest tested
step. Independent quadrature of the potential followed by finite differences
recovers the field within \(8.2\times10^{-11}\).

The nonlinear test launches vertical offsets of 0.01, 0.1, 0.25 and 0.4 times
the full gap in case A. At the largest launch, the integrated trajectory
reaches only \(|y|/g=0.41817\), within the physical half-gap and pole-free
strip. Halving the integration step changes the trajectories by less than
\(9.3\times10^{-14}\) after the stated 1 m normalization; relative momentum
magnitude is conserved within \(1.2\times10^{-15}\).

Final vertical position errors relative to the analytic field are:

| Initial \(y/g\) | Bundle truncation [m] | Potential \(N=2\) [m] | Potential \(N=4\) [m] |
|---|---:|---:|---:|
| 0.1 | \(2.99\times10^{-6}\) | \(4.15\times10^{-10}\) | \(4.58\times10^{-14}\) |
| 0.25 | \(5.78\times10^{-5}\) | \(4.92\times10^{-7}\) | \(3.71\times10^{-9}\) |
| 0.4 | \(3.93\times10^{-4}\) | \(4.47\times10^{-5}\) | \(4.99\times10^{-6}\) |

The slower convergence at large vertical offsets is physical for this
analytic profile: those rays approach its complex singularities. A fixed
low-order expansion therefore needs an explicit amplitude-dependent error
assessment. Linear-map agreement cannot validate nonlinear tracking over
the entire aperture.

## Consequences and remaining work

The construction supplies a Maxwell-consistent local reference field and
validates the bundle's face-normal first-order response. It does not change
that response into the saved COSY FR 3 map. COSY FR 3 adjusts its reference
trajectory for midpoint symmetry; an unadjusted comparison needs FR 2.5 or
an explicitly matched reference. No COSY runtime is present in the bundle,
so the case-A difference was not assigned to a field error in the original
investigation. Eremey's subsequent FR 2.5 comparison resolves that vertical-block
discrepancy; see EREMEY-REPLY-20261201.md.
[COSY 10.2 manual, section 3.3.7](https://www.bmtdynamics.org/cosy/manual/COSYBeamMan102.pdf).

Before production integration, the model still needs an admissible
horizontal/vertical domain, a rule for overlap and unsupported profiles,
and a support strategy that does not silently violate Maxwell's equations.
Any target-FINT profile fit must pass the pole/aperture test as well as
quadrature. A measured or computed magnet field remains necessary to assess
physical fidelity near the pole surfaces.

Future native host/device implementation requires its own tests for both
edges, finite face angles, multipoles if supported, apertures and field
selection, and single-/multi-rank execution. This standalone Python
calculation contains only the dipole candidate. No closed-orbit solver or
production baseline regeneration is needed to establish the results above.

All checks in the supplied validation scripts pass. Reproduction commands,
data provenance and numerical artifacts are recorded separately in
RUN.md and the JSON/CSV outputs.
