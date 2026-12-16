# Matched OPALX–PyFFA comparison at 50 π mm mrad

## Local inputs verified

The six inputs below match the SHA-256 hashes in the LUMI study manifest, copied
from the frozen 50-case snapshot. Paths are relative to the local
`opalx-documents` repository.

| Asset | Local path |
|---|---|
| Magnetic lattice and RF definitions | `prs/693/lumi/inputs/active/lattice.in` |
| RF-on tracking deck | `prs/693/lumi/inputs/active/emittance-50/emittance-50-prod.in` |
| Fixed 300 MeV reference path | `prs/693/lumi/inputs/active/emittance-50/reference-path.dat` |
| Initial particles | `prs/693/lumi/inputs/active/emittance-50-particles.dat` |
| Source rows, longitudinal coordinates and energy labels | `prs/693/lumi/inputs/active/analysis/emittance-50-source-labels.npz` |
| Original run metadata | `prs/693/lumi/metadata/active/emittance-50/emittance-50-prod.json` |

The OPALX baseline uses 131072 equal-weight proton macroparticles,
total bunch charge 3.33252739872 µC, a transverse KV distribution with
geometric rms emittances of 50e-6 m rad per plane, and a longitudinal Gaussian
truncated at four standard deviations. The exported ensemble has mean kinetic
energy 300 MeV, rms spread 0.6 MeV and measured rms initial longitudinal
coordinate 1.499199 m. The RF-on deck uses two 60 kV gaps. Both RF cases use
`PIPEMODE=NONE`. The transverse field mesh is 128 × 128 × 763 and the tracking
step is 20 ps. The local study contains the matched ten-turn NAFF summary and
digitized published footprint. It can serve as an OPALX baseline.

## Public PyFFA material

The local public PyFFA checkout has the lattice generator
(`examples/config_Bmap.py`), tracking and space-charge source, and the
50-case tune postprocessor (`benchmarks/Benchmark_SC_kvTune.py`). The latter
references `Bmap_FD16/resultsSEO_noError_16000/` (including `SEO_r.txt`,
`SEO_pr.txt`, `BetaFuncR.txt`, and `BetaFuncZ.txt`) and
`output/NewBenchmark/FFT_Tune_kv50/particle_*.npz`. Those generated assets were
not found in the local checkouts. The public postprocessor subtracts the
energy-dependent horizontal orbit and uses FFT with explicit tune branch
shifts. Its settings are evidence for the public script, pending confirmation
of the precise Fig. 6(a) production settings. The 80,000 sample count in
that script belongs to the theory calculation.

References: [Zhou et al., Fig. 6 and Sec. IV C](https://doi.org/10.1103/q1xb-z29j)
and [public PyFFA source](https://github.com/acphymeow/PyFFA).

## Prepared shared ensemble

Run `~/.venv-h6/bin/python prepare_ensemble.py` to regenerate
`shared-ensemble.npz`. It checks all six hashes and preserves all source-row
IDs. The global azimuth is measured from the outward axis at the OPALX launch
station, increases along +OPALX z there, and is signed about that station.
Vertical position is OPALX y. The ring center is at OPALX x = -12 m, z = 0.
Momentum components are mechanical p/(mc) in this cylindrical basis.
`s_initial_m` retains the original signed launch label. The same
equal-time snapshot at t = 0 and per-particle charge apply to both codes.
The Cartesian round trip agrees to 1.78e-15 in the stored coordinates,
and converted particle energies agree with the source labels within 1e-10 MeV.

This is an interchange file. Before native PyFFA tracking, confirm its launch
columns, momentum normalization, angle wrapping and unwrapped bunch reference,
then repeat the round-trip check through its reader. The local analysis
environment lacks numba, mpi4py, and pyfftw, which are needed for the intended
native PyFFA workflow. No native PyFFA run has been validated here.

## Request to Zhou

Could you share a runnable PyFFA input bundle for the **50 π mm mrad KV case in
Fig. 6(a)**, together with the code revision and launch command? In order
of priority:

1. **Initial particle file**, including IDs and weights, column definitions,
   units, coordinate and momentum conventions, and launch section/time.
   If only a generator is available, please include its seed, transverse
   sampling and matching prescription, emittance convention, longitudinal
   profile and truncation, energy spread and correlations.
2. **Lattice and field files**, or the exact map-generation recipe and parameters,
   including the fringe model and off-midplane expansion. Please include
   the energy-dependent closed-orbit and optics tables used for tracking and
   tune extraction.
3. **Tracking and space-charge settings**, especially whether RF and longitudinal
   self-fields were active for Fig. 6(a). If active, please include the RF
   stations, voltage and phase, and the longitudinal kernel and radius.
   Please include the timestep/integrator, number of turns, particle count,
   mesh and bounds, field update cadence, and any deposition or smoothing settings.
4. **Figure data and endpoint definition.** Per-particle station records or
   the paired tune values with particle IDs would allow a quantitative
   comparison. Please confirm the sampling, number of turns fitted, discarded
   turns, tune estimator and branch, and how the horizontal value 2.7417 was
   selected. A frozen particle snapshot with reference fields or kicks would
   also help isolate the solver comparison.

## Proposed order

Start with our exported ensemble as an independent shared-input study. Compare
the same lattice with RF and space charge disabled, then transverse fields or
Lorentz-force kicks for the identical frozen snapshot with longitudinal
self-fields disabled. Align frames, signs, units, and particle IDs before
comparing kicks. Next compare transverse space-charge tracking with the same
sampling and fit windows. Test RF with the same finite-spread ensemble only
after the magnetic and transverse checks. Keep Zhou’s Fig. 6(a) replication as
a separate result using the authors’ inputs and endpoint definition. Put the
finite-disk longitudinal comparison after confirmation of the production
switch and model.
