# PR #300 — BeamBeam interaction and validation

Updated: 16 December 2026. This directory is the maintained Markdown record for
[OPALX PR #300](https://github.com/OPALX-project/OPALX/pull/300).
Update these notes here; the former paths contain redirects rather than copies.

## Current state

Code: `/Users/adelmann/git/opalx-beambeam`, local branch
`codex/beambeam-recovery`, tracking `origin/271-implement-interation-point-element`.
The latest master merge is committed and pushed to PR300's existing head branch.
It adds the approved generic interaction hook after master's population gate,
preserving default solver dispatch, analytic bypass, RZ birth-step ordering and
profiling. No physics kernel or numerical tolerance was changed by the conflict
resolution. Code, inputs, scripts, raw data, figures and the LaTeX manuscript
remain in the source checkout.

Both legacy and explicit timed emitted-file formats remain supported. See the
[header repair and validation](diagnostics/EMITTED_HEADER_REPAIR_20261122.md)
for the original compatibility checks and independent P3M discrepancy.

Current GCC15/SERIAL validation passes 22 focused CTest entries and 24 unit-suite
launches across 1/2 ranks. Eight before/after runs of the existing coarse Track-12
and timed-pair cases preserve witness clocks, IDs and phase space exactly at
each fixed rank count. Survivor deletion/H5 checks pass. Raw ID labels differ
between rank counts in both old and merged runs; this is not renumbering within
a history. This local validation used SERIAL, not OpenMP or GPU execution.
See [scope, reproduction and compiler diagnosis](diagnostics/MASTER_MERGE_VALIDATION_20261211.md).

The latest GH200 CI inspected on 16 December has successful CUDA Debug/Release
builds and 231/233 passing unit entries. Field services now pass; the remaining
failures are the corrupt-HDF5 diagnostics crash and its two-rank timeout.
The unchanged full diagnostics suite passes on Merlin6 A100 on 1/2 ranks,
including three independent repeats per rank count without GDB. No source fix
is justified yet: a native backtrace from the failing GH200 environment is
needed. See [current A100 checks and GH200 limitation](diagnostics/HDF5_A100_RECHECK_20261216.md).
The [12 December CI record](diagnostics/GH200_CI_DIAGNOSIS_20261212.md) is historical,
including its 44 passing regressions and 436/436 numerical checks; those totals
were not revalidated for the latest pipeline. These checks do not substitute
for a new matched full Track-12 GPU comparison.

The requested Lumi pull, rebuild, 1/2-rank smoke gate and conditional Track-12
rerun did not start: both SSH attempts on 12 December were closed before login
with a maintenance message. No remote source or run data changed. Access must
be checked before resuming; do not describe that requested workflow as complete.

GCC15 is not failing. The local AppleClang21/SDK27.2 build is blocked by the
unchanged `LossDataSink.h` comparator. A standalone reproducer fails on that
stack but passes with GCC15 and the other checkout's Homebrew Clang21.1.8/SDK26.2
stack; an explicitly named comparator also compiles with AppleClang. No source
fix for this separate portability issue has been applied.

The earlier November merge changed Experiment 3's post-emission clock by 78.2 fs.
The [identical-timestep control](diagnostics/IDENTICAL_TIMESTEP_COMPARISON_20261129.md)
isolates that offset: old and merged Experiment 3 use the same 921.823140 fs
timestep for 160 steps. On both 1/2 ranks, clocks, steps, IDs and emission counts
match exactly, without interpolation. Maximum lab-frame trajectory differences
are 1.19e-15 m and 2.20e-13 in momentum divided by mc, consistent with roundoff.
The previous micrometre-scale discrepancy disappears for this case; this is
not a timestep/mesh convergence result.

Only primary container 0 deposits charge. Passive electron/positron witnesses
sample the physical-plus-mirrored primary field. The IP is the element midpoint.
The longitudinal field window is IP ±10 mm; the transverse mesh follows the
combined primary/witness envelope without shrinking. Finite witnesses outside
the longitudinal window receive zero BeamBeam E/B without deletion, reflection,
wrapping or ID changes, and resume sampling on re-entry. The solve stops after
the complete primary exits the downstream field window, without retiring
primary container 0. `RETIRE_TIME` is removed.

This hard cutoff neglects a physical far-field impulse. Passing implementation
tests does not establish window-size, timestep or mesh convergence.

## Latest evidence

| Case | Configuration | Result |
| --- | --- | --- |
| Latest master merge, CPU | GCC15/SERIAL, one thread/rank; 1/2 ranks | 22 CTest entries and 24 MPI suite launches pass; fixed-rank witness states unchanged in eight regression runs |
| GH200 CI, 12 December | CUDA Debug/Release; unit jobs and regression artifact | Builds pass; units 226/230 pass; all 44 regression simulations and 436 numerical checks pass. Four unit entries remain unresolved |
| GH200 CI, inspected 16 December | CUDA Debug/Release | Builds pass; units 231/233 pass. Diagnostics crash/two-rank timeout remain; field services pass |
| Merlin6 A100, 16 December | Current unchanged diagnostics source; CUDA/SERIAL, shared RelWithDebInfo, HDF5 2.2.0; 1/2 ranks | All 11 tests pass under GDB and in three independent plain launches per rank count; no timeout. GH200 failure not reproduced |
| CPU regressions | Field services on 1/2/4 ranks; deletion/H5 on 1/2 ranks | Boundary, re-entry, collective guard, persistent survivor IDs and phase space pass |
| Lumi GPU regressions | Field services on 1/2 ranks | Applicable tests pass |
| Figure 6(b), new Track-12 | One MI250, 400,000 fixed primaries, 256×256×128, 1,501 steps | 472.25 s; manufactured relative L2 errors: x 0.853738%, longitudinal 0.117302% |
| Lumi Track-12 old/November-merged repeatability | Four ABBA runs, same GPU, 400,000 fixed primaries, 256×256×128, 1,501 steps | Old–old max y difference 0.0239 nm; merged–merged 0.00163 nm; old–merged 40.017–40.029 nm. Reproducible saved-build difference; source/dependency cause not isolated |
| Nonzero-y source controls | CPU 1/2 ranks; Lumi one-rank ten-step controls, production mesh | Reflecting the source reverses the kick; centering bounds changes it by 0.58%; y-pairing at fixed total charge removes the initial kick to numerical precision. Full-length control analysis remains outstanding |
| Full Lumi Experiment 4 | One MI250, 10,000 evolving primaries, 16³, 1,297 witnesses/species, 26,576 steps | Completes at 1.600001 ns in 477.98 s; 643 electrons/731 positrons survive, with no ID replacement or post-loss trajectory jump |
| Matched old Lumi Experiment 4 | Identical inputs, pre-cutoff binary | Reproduces window-exit gather abort; common old/new histories agree within 1.25×10⁻¹⁵ m |

Track-12 stays within 1.65 mm of the IP: it tests preservation inside the window,
not force truncation accuracy. Experiment 4 tests losses and ballistic motion.
Its CPU/GPU final counts agree, but long-tail positions differ by up to 0.454 mm
and two intermediate snapshots differ in loss timing. This is not bitwise
cross-architecture agreement.

## Experiment 4 versus Track-12: physics interpretation

Track-12 has a nearly nondivergent, narrow primary with `BBRIGID=TRUE`, and
six artificial witness pairs born from −3.002 to +1.999 ps relative to nominal
overlap, with zero transverse momentum. Birth positions are correlated with
birth times; they are not all exactly at the IP.

Experiment 4 is a legacy production-geometry/loss test, not yet the validated
production physics model. It starts with a 1.944 µm entrance spot and 2.674 mrad
divergence, without focusing or position–momentum correlations to create a
waist at the IP. Unforced drift over 17 cm predicts 455 µm; stored CPU diagnostics
give 436×444 µm near overlap, versus about 1.92 µm for the Track-12 fixed input.
`BBRIGID` suppresses collective kicks, not ordinary drift; the flag alone
would not keep the divergent Experiment 4 source narrow.

Experiment 4 injects all witnesses 16.747 ps before nominal overlap. By overlap
the new Lumi positrons have median radius 2.47 mm; their initial transverse
speeds predict 2.50 mm of free-flight travel. Repeated positron oscillations
are absent in both old and new Experiment 4; one positron turns once. Source,
timing and witness phase space strongly explain the contrast, but their
individual contributions have not been isolated. Mesh resolution also differs.

The source measurements use earlier two-rank CPU snapshots because primary
H5 output was disabled in the new GPU run. Witness envelopes use the new GPU
data. Track-12 source constancy is a free-drift prediction from its fixed input,
not a measured GPU primary history.

Next: define the intended primary waist/correlations at the IP; separately
control source preparation and witness birth timing; then establish mesh,
timestep and force-window convergence with the full timed CAIN population.

Deferred design option: `COLLISION=TRUE, REPEATS=0` could select our two-primary
model through shared solver infrastructure, retaining reflection and separate
velocity-dependent field composition. Flag placement and implementation are
not decided. See the [saved proposal](HANDOFF.md#deferred-proposal-collision-with-repeats--22-november-2026).

## Document inventory and former paths

| Former path in the source checkout | Maintained note |
| --- | --- |
| `sandbox/BEAMBEAM_PHYSICS_AND_VALIDATION.md` | [Physics and validation](BEAMBEAM_PHYSICS_AND_VALIDATION.md) |
| `sandbox/Experiments.md` | [Experiment guide](Experiments.md) |
| `BEAMBEAM_REDESIGN_STATE.md` | [Redesign history](BEAMBEAM_REDESIGN_STATE.md) |
| `HANDOFF.md` | [Chronological handoff](HANDOFF.md) |
| `PYTHON_SCRIPTS.md` | [Historical Python inventory](PYTHON_SCRIPTS.md) |
| `sandbox/experiment-3/FIRST_WITNESS_DIAGNOSIS.md` | [First-witness diagnosis](diagnostics/FIRST_WITNESS_DIAGNOSIS.md) |
| `sandbox/lumi-validation-20261120/STATUS.md` | [Initial Lumi validation](campaigns/lumi-validation-20261120/STATUS.md) |
| `sandbox/lumi-cutoff-20261122/STATUS.md` | [Lumi Track-12 cutoff](campaigns/lumi-cutoff-20261122/STATUS.md) |
| `sandbox/lumi-experiment4-cutoff-20261122/STATUS.md` | [Lumi Experiment 4 and model diagnosis](campaigns/lumi-experiment4-cutoff-20261122/STATUS.md) |
| `sandbox/experiment-4/results/cutoff-20261122-study/REPORT.md` | [CPU cutoff study](reports/CPU_CUTOFF_VALIDATION_20261122.md) |

Dated logs retain their execution-time state. This index supersedes historical
“not committed”, “not implemented” and “running” statements. Repository
instructions (`AGENTS.md`), project/build READMEs and `VENV.md` remain with code.
Generated per-run reports remain beside their data, except the authored CPU
cutoff study moved above. Unrelated Lumi master experiments remain out of scope.

## Reproduction and data

Commands and `sandbox/...` paths in these notes refer to the source checkout:

```sh
cd /Users/adelmann/git/opalx-beambeam
```

Use `~/.venv-h6` for local analysis. See [Experiments.md](Experiments.md) for
commands. Lumi source: `/flash/project_465002453/opalx-beambeam-recovery-20261120`.
The remote campaign roots, with case-local Slurm scripts and logs, are:

- `/flash/project_465002453/bb-validation-e24dc9218-20261120`.
- `/flash/project_465002453/bb-cutoff-track12-20261122`.
- `/flash/project_465002453/bb-experiment4-cutoff-20261122`.

Local raw data, metrics and figures remain in the corresponding `sandbox/lumi-*`
directories. Recent figures and manuscript (sibling-checkout links work locally):

- [New Figure 6(b)-style comparison](../../../opalx-beambeam/sandbox/lumi-cutoff-20261122/track12/results/track12_cain_vs_opalx.png).
- [Experiment 4 trajectories](../../../opalx-beambeam/sandbox/lumi-experiment4-cutoff-20261122/comparison/all_trajectories.png).
- [Fixed-ID positron histories](../../../opalx-beambeam/sandbox/lumi-experiment4-cutoff-20261122/comparison/positron_oscillations.png).
- [Source evolution and birth timeline](../../../opalx-beambeam/sandbox/lumi-experiment4-cutoff-20261122/model-comparison/primary_evolution_and_births.png).
- [LaTeX manuscript](../../../opalx-beambeam/sandbox/note/bb-note.tex), unchanged in location with its figure assets.

Generated figures remain in the source checkout; links above point to the
retained local data and manuscript rather than publishing duplicate assets.
