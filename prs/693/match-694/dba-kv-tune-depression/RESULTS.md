# DBA: analytic KV tune-depression reference

The DBA provides an independent transverse space-charge benchmark. Its analytic hard-edge optics reproduce the OPALX zero-current tunes within 3.3e-10. A periodic coasting-KV envelope calculation then gives current-dependent particle tunes and a separate check of collective envelope stability.

This first reference assumes a **coasting beam**, with current as a parameter. The existing short test bunch is not reinterpreted as a coasting beam. No OPALX source or example input changed; no finite-current OPALX MATCH result is claimed here.

## Lattice and coordinates

Inputs: `/Users/adelmann/git/rings/match-test/dba`. Each of six identical cells contains two sector bends of length pi/3 m and radius 2 m, two 1 m drifts and one 0.2 m quadrupole. The circumference is 25.7663706144 m. Hard edges and zero bend-edge focusing are used.

The beam is 250 MeV electrons, momentum 0.2505104781131461 GeV/c, beta*gamma = 490.2367766375. Normalized RMS emittances are 2e-6 m horizontally and 7e-6 m vertically, without a pi factor. Geometric emittances are epsilon_i = epsilon_N,i/(beta*gamma).

The reference uses local displacements and slopes `(x,x',y,y')` and path length s. OPALX MATCH stores mechanical `(x,px,y,py)` with momenta in p/(mc). At the field-free launch section, px = (beta*gamma)*x' and py = (beta*gamma)*y' to linear order. Laboratory y is vertical; the ring lies in the x/z plane. Momentum spread and dispersion contributions are omitted in this coasting transverse reference.

| Element | kappa_x [m^-2] | kappa_y [m^-2] |
|---|---:|---:|
| Sector bend | 0.25 | 0 |
| Drift | 0 | 0 |
| Quadrupole | -2.84 | +2.84 |

The quadrupole signs follow the existing physical-gradient and electron-charge conventions in `OpalQuadrupole::update()` and `Multipole::computeField()`. They were not changed.

## Analytic force and envelopes

For RMS widths X, Y, geometric RMS emittances epsilon_x, epsilon_y, and current magnitude I [A], the free-space coasting-KV equations are

\[
X''+\kappa_x(s)X-\frac{\epsilon_x^2}{X^3}-\frac{K}{2(X+Y)}=0,
\qquad
Y''+\kappa_y(s)Y-\frac{\epsilon_y^2}{Y^3}-\frac{K}{2(X+Y)}=0,
\]

\[
K=\frac{2I}{I_A\beta^3\gamma^3},\qquad I_A=\frac{4\pi\epsilon_0mc^3}{|q|}.
\]

See [Qiang, PRAB 21, 034201 (2018), Eqs. (1)–(3)](https://journals.aps.org/prab/pdf/10.1103/PhysRevAccelBeams.21.034201). Here I_A = 17045.0902311 A and K/I = 9.95893795776e-13 A^-1. Classical KV boundary radii are a = 2X, b = 2Y; boundary emittances are four times the RMS values. See [Sacherer, PAC 1971, pp. 1105–1107](https://proceedings.jacow.org/p71/PDF/PAC1971_1105.PDF).

The internal single-particle defocusing coefficients are

\[
S_x=\frac{K}{2X(X+Y)},\qquad S_y=\frac{K}{2Y(X+Y)}.
\]

X, X', Y and Y' must repeat after each cell. The unwrapped particle tunes then follow from

\[
Q_x=\frac{6}{2\pi}\int_{\rm cell}\frac{\epsilon_x}{X^2}\,ds,
\qquad Q_y=\frac{6}{2\pi}\int_{\rm cell}\frac{\epsilon_y}{Y^2}\,ds.
\]

Tune-depression ratios are eta_i = Q_i(I)/Q_i(0). The force law is analytic; periodic envelopes and phase integrals for this lattice are evaluated numerically. A single smooth-focusing closed form is not exact for this DBA.

As an independent normalization check, a round beam in constant focusing k0^2 has

\[
\eta=\frac{1}{\sqrt{1+\chi^2}+\chi},\qquad \chi=\frac{K}{8k_0\epsilon_{\rm rms}}.
\]

The diagnostic reproduces this closed form for chi = 0, 0.01, 0.1, 1 and 10.

## Results

Analytic hard-edge map multiplication gives Qx(0) = 0.770107569133 and Qy(0) = 1.689536397020. Previously recorded native OPALX COF results at `e7d1fe5d452c5335e8b514a463ac9b6beb00acc8` give 0.770107569456 and 1.689536396776. These are full tunes, rather than aliased one-turn eigenphases.

The weak-current formula, evaluated on zero-current optics, is

\[
\Delta Q_i=-\frac{1}{4\pi}\oint\beta_i(s)S_i(s)\,ds+O(I^2).
\]

For this DBA it gives, with I in amperes,

\[
\Delta Q_x=-1.109258383\times10^{-4} I+O(I^2),\qquad
\Delta Q_y=-3.981154992\times10^{-5} I+O(I^2).
\]

The slopes also satisfy the analytic sum rule
epsilon_x*dQx/dI + epsilon_y*dQy/dI = -C*(K/I)/(8*pi).

The self-consistent periodic-envelope results are:

| Current [A] | Qx | Qy | eta_x | eta_y | Envelope spectral radius per cell |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.770108 | 1.689536 | 1.000000 | 1.000000 | 1 |
| 100 | 0.759058 | 1.685570 | 0.985652 | 0.997652 | 1 |
| 1000 | 0.663792 | 1.651228 | 0.861947 | 0.977326 | 1 |
| 5000 | 0.354373 | 1.528061 | 0.460160 | 0.904426 | 1 |
| 10000 | 0.186981 | 1.423308 | 0.242799 | 0.842425 | 1.037225 |

High currents are formal numerical test parameters, not an operating proposal for this electron ring. Relativistic suppression makes low-current effects small. Smearing the existing 1 fC test charge uniformly around the ring gives only 11.635 nA and weak-current tune shifts of approximately -1.29e-12 and -4.63e-13.

Using SIGMAZ = 1 nm to infer a Gaussian peak current instead gives about 119.6 A. That very short bunch does not satisfy the long-beam assumption and cannot be interpreted using this coasting model.

The particle maps remain stable at all sampled currents. However, the collective envelope map is unstable at sampled currents 9600–10000 A. A periodic envelope still exists. The lower instability edge lies between the sampled 9500 and 9600 A points; no boundary refinement was performed. The vertical bare phase advance is about 101.37 degrees per cell. Periodicity alone does not establish a stable collective equilibrium.

![DBA coasting-KV tune depression](dba-kv-tune-depression.png)

The upper panel shows horizontal and vertical particle tune ratios. The lower panel shows the largest eigenvalue modulus of the one-cell linearized envelope map; values above one indicate collective instability. All points use self-consistent periodic envelopes, rather than frozen zero-current density.

## Verification and limits

The independent C++20 diagnostic uses RK4 steps aligned to element boundaries and a damped Newton solve for one-cell periodicity. Its Jacobian is differentiated directly from the RMS equations. It propagates depressed particle maps and the 4x4 envelope variational map. Base R independently checks the latter's eigenvalues.

All checks passed:

- Round-beam closed form, zero-current analytic tunes, weak-current slopes and the emittance-weighted sum rule. At 0.01 A, the finite-current slope differs from first order by less than 5.8e-7 relative.
- Covariance transformed to the actual OPALX launch section, after B1 and half of D1: maximum componentwise relative difference 7.83e-9 from the recorded native MATCH covariance.
- One-cell variational matrix versus finite differences of the nonlinear envelope flow: maximum scaled difference 4.05e-10.
- All 101 currents: periodic envelope, particle-map determinant, covariance invariance, phase-integral agreement and envelope symplecticity.
- At the finest resolution, maximum scaled periodic residual 2.40e-14 and envelope symplectic error 3.65e-14.
- Maximum tune change from 5 mm to 2.5 mm steps 5.51e-11; refinement ratios approximately 16, as expected for RK4.
- Independent R eigenvalues agree with the symplectic-polynomial spectral radius within 3.86e-13. The largest spectral-radius change from 5 mm to 2.5 mm steps is 6.93e-10.

This serial diagnostic changes no MPI or device code. The native zero-current comparison data was already checked on one and two ranks in the preceding all-ring validation. The production unit suite was not rerun for these standalone analysis files.

Next, compare TPS space-charge kicks and NS convergence against this reference with consistent density normalization. The existing `UniformEllipsoid` profile is a finite 3D spatial ellipsoid with semiaxes sqrt(5) times the RMS widths, not a classical 2D KV distribution. Finite-bunch 3D equilibrium and its longitudinal constraint remain separate work. Overlapping elements remain deferred.

## Reproduction

Run in this directory with C++20, base R and gnuplot with Cairo terminals:

```sh
clang++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -Werror kv_reference.cpp -o kv_reference
./kv_reference 0.01 reference-10mm > reference-10mm.log
./kv_reference 0.005 reference-5mm > reference-5mm.log
./kv_reference 0.0025 reference-2p5mm > reference-2p5mm.log
Rscript check_reference.R > checks.log
/opt/homebrew/bin/gnuplot plot_reference.gp
```

`reference-2p5mm.csv` contains the reported scan. Profile files contain one cell of RMS envelope data at selected currents. Companion matrices, refinement results, logs, PNG/PDF figures and `provenance.json` retain the diagnostic evidence. No Python scripts or additions to the ring input package were needed.
