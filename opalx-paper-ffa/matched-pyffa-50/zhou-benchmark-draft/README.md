# Zhou benchmark, 50 mm mrad

This is a local OPALX input draft for Zhou's controlled benchmark. Use the
[pinned benchmark](https://github.com/acphymeow/PyFFA/tree/e417fe45fdce822e306e00b37cff74c6d1a58f00/benchmark_OPALX)
for generation and analysis. The earlier shared-ensemble.npz belongs to the
131072-particle equal-time OPALX study. The draft requires zhou50-emitted.dat.

## Input differences and checks

| Item | Frozen OPALX case | Zhou benchmark and draft |
|---|---|---|
| Charge and optics | 300 MeV, 2.08e13 protons, FD16, MAX_Y_POWER=5 | Retained. Test analytic magnets versus sampled PyFFA maps on and off midplane. PyFFA M=2 includes fifth-order terms. |
| Beam | 131072 weighted particles, geometric rms 50e-6 m rad per plane | 200000 particles at the same total charge, 1.04e8 protons per macroparticle, same emittance in SI. |
| Launch | Equal-time populated bunch, 0.6 MeV rms kinetic-energy spread | Time-dependent injection at azimuth 0. Use PyFFA's energy-dependent launch Twiss/orbit and its 4D KV shell with a bivariate Gaussian truncated on the four-sigma ellipse. Parent sigma_s=1.5 m, sigma_E=0.562875148 MeV and rho(time,energy)=-0.004549287. Report the realized moments after truncation. |
| RF | 60 kV per gap at 25 and 205 degrees | 50 kV per gap at 20 and 200 degrees, harmonic 1, synchronous phase zero. Draft uses a 50 mm hard-edge cavity at 1 MV/m and phase offsets from the POLYLINE reference flight times. Verify the transit-integrated kicks versus PyFFA's spatial RF map and 0.6 m FWHM profile. |
| Transverse SC | Fixed planar path, 128 × 128 × 763 mesh around the ring, midpoint field solve each step | Retained for the first comparison. PyFFA has 128 adaptive longitudinal slices, including two halos of four slices, 128 × 128 transverse nodes, transverse range parameter 12 in sigma units, 0.995 core fraction and field update every 20 steps (400 ps). Equate physical resolutions in a sensitivity run, not the longitudinal slice counts. |
| Integration | Native OPALX device Boris/PIC at 20 ps | Keep 20 ps. PyFFA uses RK4 and holds SC between updates. Measure the combined effect of tracker and field-update differences with zero-current and timestep/cadence controls. |
| Aperture | No equivalent explicit annular PyFFA loss cut in this deck | PyFFA enables radius 10.3–12.3 m and vertical coordinate ±0.14 m. Count particles reaching either boundary and record survival consistently before comparing tune cohorts. The probe span is an observation range, independent of the physical aperture. |
| Tune records | Eight stations; ten nominal turns with NAFF; separate plane minima | Draft records at azimuth 30° in OPALX X–Z. Use 25,000 IDs common to both trackers and the first 101 ordered crossings per ID for 100 phase advances. The draft step cap includes a 200 ns lead-in and 100.35 reference periods. Confirm the crossing count before fitting. |

## Shared launch and measurement

1. Generate the six PyFFA orbit/Twiss tables (SEO_r, SEO_pr, BetaFuncR/Z,
   AlphaFuncR/Z) at the pinned revision. Capture and hash one launch from
   main_initial.generate with its sorted IDs. Replay that launch in both
   codes. A generated sample matches the specified distribution. Independently
   generated ensembles support a statistical comparison across realizations.
2. Map each launch at azimuth zero to OPALX x=r−12 m, y=PyFFA vertical,
   z=0. Derive the mechanical momentum components from the angles using
   the pinned PyFFA tracker convention and kinetic energy. OPALX's
   EMITTEDFROMFILE columns are x px y py t pz, with momenta in p/(mc).
   Preserve source rows and verify PyFFA IDs against OPALX IDs at emission.
   The file time in seconds is minus the signed PyFFA injection time.
   OPALX centers this file mode on the midpoint of the earliest and latest
   pulse times. Set the source T0 to 200 ns plus the actual pulse midpoint
   so that the OPALX birth time is 200 ns plus the original PyFFA time.
   Validate the mapping with a few tagged particles before full tracking.
3. Compare zero-current magnetic fields and closed-orbit/phase data in the
   same frame, then RF-only energy kicks and synchrotron motion. Use the
   same elapsed clock in both codes. Compare frozen-snapshot line density,
   transverse fields and physical kicks per ID before allowing the
   beams to evolve. Track a short pilot with RF and transverse SC, checking
   charge, losses, envelopes and longitudinal moments. Inspect cadence
   and grid sensitivity before spending time on 100 turns.
4. Apply Zhou's phase-advance analysis to both records with the same
   energy-dependent orbit/Twiss normalization, tune branches, and sample
   IDs. OPALX y corresponds to PyFFA z. Report the paired point minimizing
   Qx+Qvertical, core or footprint quantiles, and the acceptance and loss
   counts. Keep the old NAFF results as a separate estimator check.
   For identical IDs, compare per-ID tune differences as well as the
   distributions. Check the sensitivity of the minimum to the chosen sample.

The published benchmark marker for this new setup is (2.74594, 2.31860).
The historical injection-painted Fig. 6(a) FFT value belongs to the earlier
study. The controlled benchmark can be run from generated inputs. A numeric
reference tune or trajectory export is useful if we want to compare directly
with Zhou's particular published realization.

Static verification checked the three frozen source hashes, unchanged
magnetic text, input tokens and the RF and duration arithmetic. The draft
has no generated launch file, native startup result, or job submission.
