# Two-gap RF smoke and production gate

Study root on LUMI: `/flash/project_465002453/2d5-PRAB-PAPER`.
Workflow scripts live in its `analysis` directory. The active, previously
prepared input files are used without regeneration or edits.

The three smokes track 131072 particles for 1.25 nominal turns with 20 ps
steps, two 60 kV hard-edge RF gaps, 0.6 MeV initial rms kinetic-energy spread,
and the transverse FFT2D5 self-field. Longitudinal self-fields remain off.
The full-ring grid is 128 x 128 x 763, approximately 128 cells over the
nominal 12 m bunch. Production tracks ten nominal turns.

The executable is pinned to
`/flash/project_465002453/opalx-pr693/bin/opalx-production-f8ac63538915`,
SHA256 `cf61045331591c77b477476280790a1806159e6ebb8ead05f5f7f7af25e9ca3c`.
Each output records the actual executable and snapshots its input files.
The run launcher uses `srun` directly. Timing comes from native `timing.dat`.

## Submitted workflow

Smoke jobs: 50 -> 24064980; 70 -> 24064981; 90 -> 24064982.
Gate job: 24065014, dependent on successful completion of all three smokes.
The durable job and input-hash ledger is `rf-smoke-request-20261127.json`.
Do not resubmit these scripts to repeat an existing request.

The first gate rejected equivalent `/flash` and `/pfs/lustref1/flash` path
spellings. Its failed report is preserved. After correcting the check to
compare resolved targets, gate 24065126 passed all three cases with the
same physics tolerances and executable hash. Production jobs are 24065128
(50), 24065129 (70) and 24065130 (90). See the results directory for the
complete metrics and phase-space figures.

The gate checks the final particle IDs, finite phase-space coordinates,
constant particle count throughout the statistics, physical duration,
coverage of all eight standard stations and both RF centers, RF phases and
fitted kick amplitudes, and full-cohort longitudinal moments at station 0
on turn 1. It writes phase-space and RF-kick figures and a JSON report to
`analysis/results/rf-60kv-smokes-20261127`.

Each gap voltage is estimated by regressing the kinetic-energy difference
between its two bracketing standard probes against sine of phase at the gap
center. Intervals are paired by particle ID and time, including particles
initially ahead of station 0. Gap 0 uses the complete turn-1 cohort at its
upstream station; gap 1 uses the complete first pass. Mixing leading and
trailing particles from different physical passes could bias the inferred
RF voltage through their different self-field work. The fit includes an intercept for average
transverse self-field work. It is an ensemble operational check: transverse
self-field work and momentum interpolation at the probes contribute noise.
Separate local RF-only tests measured both 60 kV gaps directly.

Engineering smoke acceptance ranges are recorded in the script and request
ledger: fitted voltage 51--69 kV; circular mean phase within
0.05 rad of zero; phase rms 0.06--0.22 rad; turn-1 energy rms 0.54--0.66 MeV;
longitudinal rms 1.35--1.65 m; centroid within 0.03 MeV and 0.10 m.
The voltage-fit standard error must be below 1 kV so an unresolved estimate
cannot accidentally satisfy the amplitude interval.
These deliberately broad operational gates detect gross failures. They
do not establish numerical convergence or long-term matching over the
approximately 246-turn synchrotron period.

Only if all three cases and all input/code hashes pass does the gate submit
production for 50, 70 and 90. It writes each submitted job ID immediately
to the ledger. An exclusive submission marker blocks accidental repeats.
On any failure, inspect `diagnostics.json` and the gate log before taking
further action. A partial submission requires inspecting the ledger and
Slurm first; do not remove the marker and blindly retry.

## Repeat diagnostics without submitting jobs

On LUMI, after the three smoke outputs are complete:

```bash
base=/flash/project_465002453/2d5-PRAB-PAPER
export PYTHONPATH="$base/analysis:$base/analysis/python-deps"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
~/.venv-h6/bin/python "$base/analysis/validate_rf_smokes.py" --base "$base"
```

This recomputes diagnostics and figures without starting production. Use a
compute allocation for the analysis. The checked batch wrapper is
`validate_rf.sbatch`; its `--submit-production` flag is intentional for the
original authorized workflow, and should not be added to diagnostic replays.

The local reader/pairing test also recovered 60.014 +/- 0.088 kV and
60.035 +/- 0.077 kV from the independently completed 33-particle local
RF-only fixture. That check validates the analysis path; these values are
not the new full-KV LUMI smoke results.
