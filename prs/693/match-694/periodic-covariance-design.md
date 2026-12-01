# Proposed periodic 6D RMS covariance solver

Status: discussion only. No production changes, tests, commit or issue update in this turn. Current implemented foundation is the host analytic tensors, 6D chart/kick adapters and NS/Strang transport. Current MatchedCovariance/LinearMapEigenAnalysis remain explicitly 4D.

## Problem and periodic section

Let Phi(Sigma) be a complete self-consistent NS pass: recompute every midpoint density and tensor from the trial covariance. Seek centered SPD Sigma* with Phi(Sigma*)=Sigma*, prescribed positive canonical eigenemittances and fixed physical bunch charge/model.

The returned 6D particle matrix M(Sigma) is frozen along that trial trajectory, so Sigma_exit=M Sigma M^T. It is not D Phi, the derivative of the covariance map including density response.

Before comparing input/output covariances require a closed reference orbit and a declared periodic section identification. SpaceChargeTransportPlan presently supports arbitrary transit passes; its exit is not automatically its entrance. A ring return advances referenceTime by a turn. For the initial static ring, identify that time advance explicitly, validate physical section/frame/species/reference normalization/field periodicity and record COF closure residuals. Any required frame/gauge bridge P must be explicit. The effective periodic map is A=P M and Phi=P Sigma_exit P^T. Do not relabel arbitrary exit charts or hide orbit errors in covariance fitting.

## Recommended longitudinal constraint

Prescribe three normalized RMS canonical mode eigenemittances eps1,eps2,eps3 >0, in metres without a pi factor, using momentum pi normalized by mc. Define eigenemittances by spectrum(J Sigma)={+-i eps_k}. The matched bunch length, longitudinal momentum width and position-momentum correlation are outputs, generally varying around the ring.

The third mode may be longitudinal-dominated in a weakly coupled seed, but fully coupled modes do not have fixed x/y/z identities. Do not equate eps3 to the projected z-plane emittance or SIGMAZ*SIGMAPZ in the coupled case. Label modes at a stated seed/anchor, then follow their symplectic subspaces continuously through iterations/charge continuation; do not reassign emittances by sorting phase every iteration.

Provide a full SPD initial covariance as a seed, normalized to the requested eigenemittances. Initial longitudinal size/spread estimates initialize shape; they do not constrain the final match. Alternative fixed sigma_z at the selected section can later be supported by an outer root on eps3, checking stable branches; existence/monotonicity/uniqueness are not guaranteed. Prescribing both longitudinal widths in addition to three eigenemittances generally overconstrains the match.

The existing 4D MOMENTS contract retains SIGMAZ/SIGMAPZ. A future full 6D matched result must instead be consumed as a complete covariance, including longitudinal correlations. Replacing its longitudinal block afterward destroys the solved equilibrium. Keep the 4D contract distinct; settle explicit-input validation when wiring the 6D result, not by silently extending 4D behavior.

## Longitudinal focusing and seeds

The current plan rejects RF. Do not assume every static magnetic ring supports a bunched periodic 6D covariance. Longitudinal slip and transverse-longitudinal coupling must be evaluated with space charge. Conversely, do not assume RF is universally necessary: space-charge/cyclotron coupling can support longitudinal oscillation in appropriate regimes (Baumgarten).

At zero charge the longitudinal block may be a shear with a Jordan pair at lambda=1, which cannot preserve a positive-definite covariance, or an identity-like neutral block with an underdetermined family. Neither is a supported isolated oscillatory mode for the first normal-mode solver. A finite-charge branch may become stable. Therefore zero-charge continuation is optional, not a required initialization. Permit a finite-charge seed/branch and reduce continuation step when a supported branch is lost; failed trials do not prove no physical solution exists.

Before promising a DBA space-charge match, inspect its 6D spectrum at zero charge and representative finite charges/seed sizes. A stable transverse 4D result supplies no longitudinal stability guarantee. A separate coasting model would require line-density physics; freezing the length of a finite 3D ellipsoid is not that model.

## Supported 6D particle modes

For a fixed-field one-turn matrix require small canonical symplectic residual, three conjugate oscillatory unit-circle pairs, small eigenpair residuals, a well-conditioned complete eigenbasis and nonvanishing symplectic norms. Initially reject near +/-1 and insufficiently separated phases with explicit marginal/resonant/ambiguous diagnostics; a semisimple resonance is not automatically a physical instability. No eigenvalue snapping or silent symplectification.

Normalize each complex mode v=a+i b using |a^T J b|=1; preserve its Krein sign. Both signs can occur in bounded coupled motion; requiring all signs positive would be an inappropriate restriction. Construct Sigma_candidate=sum eps_k*(a_k a_k^T+b_k b_k^T). Validate cross-mode symplectic orthogonality, SPD, emittances and invariance.

Similarity scales are numerical only. Undo them before physical canonical normalization or carry J_scaled=D^T J D correctly. Use six positive, fixed reference scales for residuals, not raw mixed-unit Frobenius norms. Reuse real LAPACK eigen/Schur/SVD routines; introduce a deliberate 6D module without silently changing the published 4D solver.

## Proposed first algorithm

1. Validate the periodic reference/section bridge, plan, profile, charge, seed and three emittances. Williamson-normalize the seed to the target spectrum.
2. Run a fresh self-consistent pass from Sigma_n and form the periodic particle map A_n.
3. If its modes are supported, construct the matched candidate for A_n with the requested mode emittances and continuous mode assignment.
4. Apply damping/backtracking using the actual scaled periodic residual. Preserve SPD AND the requested symplectic spectrum: covariance averaging alone changes eigenemittances. One practical proposal is SPD mixing followed by Williamson restoration of the assigned target spectrum; phase/subspace matching must be handled consistently.
5. Recompute the full self-consistent pass for every accepted/assessed candidate. Stop on physical periodicity/emittance residuals, not merely a small step. Restore the previous iterate on unsupported trials. Return nonconvergence/unsupported-trial diagnostics if backtracking fails; no global existence claim.
6. Perform a final fresh pass from the reported Sigma. Check reference closure, periodic residual, target eigenemittances, particle spectrum and symplectic/basis residuals. NS, DT, finite differences and quadrature refinement remain independent validation.

Direct turn-by-turn Sigma_{n+1}=Phi(Sigma_n) is conservative transport, not a damping mechanism. It can keep oscillating. The damped matched-eigenbasis proposal is a first method, not a guarantee of global convergence; a constrained root method can follow if needed. Failed numerical convergence is not evidence of physical instability.

Use r=||D^-1(Phi(Sigma)-Sigma)D^-T||F/||D^-1 Sigma D^-T||F, plus per-emittance relative errors and eigenbasis checks. D is fixed for a solve. Choose acceptance budgets consistent with measured map/splitting floors; do not loosen tolerances to obtain a result.

## Particle and envelope stability are different

The six eigenvalues of A(Sigma*) classify the particle map with a frozen periodic RMS self-field. Collective envelope perturbations require L=D Phi(Sigma*), including the change in midpoint densities. The current TPS polynomial supplies A, not L.

Analyze L on the fixed-eigenemittance tangent space; it is 18-dimensional for three distinct emittances, with lower dimension for degeneracies. Hamiltonian-generator perturbations deltaSigma=K Sigma+Sigma K^T, K^T J+J K=0, and a scaled SVD provide a way to construct the tangent basis without treating emittance-changing neutral directions as physical instabilities. Independent finite differences of full passes are a first implementation; differentiate the full moment flow later if useful. Never substitute the 6x6 particle Jacobian for this derivative.

Report periodicity, frozen-particle stability and envelope stability separately. A periodic solution can have an unstable envelope; an initial solver can return it as an explicitly unstable mathematical match, but must not label it a stable beam or a stable accepted launch. If envelope analysis is deferred in a staged delivery, report it as not evaluated.

## Delivery and regression proposal

First deliver a 6D normal-mode/invariant-covariance/Williamson module and explicit periodic-section validation, then the host nonlinear periodic solver, then full result/distribution/command wiring. No parser changes during the numerical foundation.

C++ fixtures: known three rotations with chosen emittances; coupled symplectic changes of coordinates and scales; both Krein signs; phase crossings/mode tracking; degenerate/resonant/ill-conditioned maps; longitudinal Jordan shear versus identity/marginality; manufactured self-consistent periodic covariance; finite-charge-only stable seed; unstable/no-supported-match fixtures; damping that cannot drift eigenemittances; independently perturbed covariance/envelope spectra; no partial result after failure; section/time/gauge mismatch rejection; and single/MPI tests. Standalone DBA scans remain outside unit_tests.

## Primary references checked

- C. Baumgarten, Transverse-Longitudinal Coupling by Space Charge in Cyclotrons, https://arxiv.org/pdf/1109.1996 (matched eigenellipsoid for given emittances/current; iterative self-fields and cyclotron longitudinal coupling).
- V. Balandin and N. Golubeva, Notes on Linear Theory of Coupled Particle Beams with Equal Eigenemittances, https://proceedings.jacow.org/ipac2019/papers/mopgw015.pdf (projected versus invariant mode emittances and canonical covariance transport).
- J. Qiang, Study of fully coupled three-dimensional envelope instability using automatic differentiation, https://doi.org/10.1103/bsvv-cdwt (21-moment envelope dynamics/stability distinct from a frozen particle map).

Algorithm, acceptance policy and initial restrictions above are proposals for this library, not claims that these references implement the same solver.
