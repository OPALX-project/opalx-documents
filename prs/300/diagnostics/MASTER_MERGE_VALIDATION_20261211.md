# Master merge: validation and outstanding controls

Updated 12 December 2026. The master merge is committed and pushed to PR300's
existing head branch. The current implementation is identified by the pushed
merge `7f66ffc53`; run evidence below predates the commit but uses its built
sources. This note records validation conditions and unresolved issues, not a
file-by-file merge history.

Follow-up: this note describes local CPU validation. Subsequent GH200 CI
findings and the blocked Lumi request are recorded in the
[GH200 diagnosis](GH200_CI_DIAGNOSIS_20261212.md) and current handoff. Do not
interpret the successful local gate as a passing GH200 unit-test suite.

## Solver contract and CPU evidence

The approved optional interaction hook runs after master's population gate and
context preparation. Returning false dispatches the ordinary algorithm once;
true means the interaction handled the step. Prepared interaction-owned solves
update counters only for completed backend work and do not re-enter the hook.
Exceptions propagate without fallback. Master's analytic population bypass,
RZ birth-before-midpoint-solve ordering, fractional birth-step state and profiling
are preserved. Collective elements retain their reference-local solve frames.
No physics kernel, numerical tolerance or new MPI/device synchronization was
introduced by the conflict resolution. Primary source:
[solver interface](../../../../opalx-beambeam/src/SpaceCharge/SpaceChargeSolver.h).

The GCC15 RelWithDebInfo/Kokkos SERIAL build passes 22 focused CTest entries and
24 unit-suite launches (12 suites on each of 1/2 ranks). Coverage includes the
new hook/gate/counter/failure tests, timed parser, field gathering and longitudinal
cutoff, witness deletion with survivor-ID/phase-space verification in H5, RZ
integration, and current FFT2D5 components. Existing tests requiring four-rank
non-slab layouts or hand-computed one-rank slabs skip at unsupported MPI sizes.
No test was disabled and no tolerance was relaxed for this merge.

Eight fixed-input tracking runs compare saved pre-merge and merged executables,
each on 1/2 ranks, with `--info 4`:

| Existing case | Source and mesh | Steps | Before/after result at each fixed rank count |
| --- | --- | ---: | --- |
| Coarse Track-12 | 2,000 fixed primaries; 16×16×32; dt = 1.8 µm/c | 1,501 | Witness IDs, clocks and stored phase space match exactly |
| Timed-pair smoke | 10,000 GAUSS primaries; 16³; emission-selected timestep then nominal 1 ps; 1,297 witnesses/species | 160 | Witness IDs, clocks, birth counts and stored phase space match exactly |

Reference positions, momenta and SPOS also match exactly. The only nonzero
before/after stored phase-space difference is the two-rank primary z component,
at most 2.1684×10⁻¹⁸ m. All stored phase space is finite and no survivor IDs
disappear in these no-loss cases. Momentum uses p/(mc).

Raw witness ID labels differ between rank counts in both saved and merged
executables. This is pre-existing creation-label/rank dependence, not reassignment
of surviving IDs within a history. Strict same-ID cross-rank comparisons reject
the differing label sets; they must not be reported as passing. The GAUSS primary
is additionally rank dependent. These coarse regressions establish neither
cross-rank trajectory convergence nor production accuracy.

## Reproduction and retained evidence

Paths refer to `/Users/adelmann/git/opalx-beambeam`. Use the same configured GCC
build and one thread per MPI rank. The local launcher requires
`--map-by slot:OVERSUBSCRIBE --bind-to none`; scripts record every command.

```sh
cd /Users/adelmann/git/opalx-beambeam
OMP_NUM_THREADS=1 /Users/adelmann/.venv-h6/bin/python \
  sandbox/master-merge-20261204/run_mpi_units.py
OMP_NUM_THREADS=1 /Users/adelmann/.venv-h6/bin/python \
  sandbox/master-merge-20261204/regress_smokes.py
```

The scripts refuse existing run folders; preserve the completed outputs and
select a fresh output root in a copy of the harness before rerunning. Outputs:
`build_gcc/test/master-merge-20261211/{mpi-units,smokes}/summary.json`, per-run
commands/logs, input decks and H5 files. Frame checks are in
`smokes/reference-frame-comparison.json`; the saved old executable is under
`build_gcc/test/master-merge-20261211/bin/`. Build and CTest logs are in
`sandbox/master-merge-20261204/`. No new cluster run or OpenMP/GPU validation of
this merge is claimed. Existing scientific experiment directories were not moved
or renumbered; these are implementation regressions, not a new study.

## Compiler portability

GCC15.2 is successful. AppleClang21 with Xcode SDK27.2 fails when inserting
`SetStatistics` into `std::set`: its libc++ path substitutes `std::less<void>`
for the supplied `std::less<SetStatistics>` specialization and then requires a
missing operator<. This failure reproduces in a standalone program with no
OPALX, MPI, Kokkos or HDF5 dependencies. The same program compiles with GCC15
and with the other local checkout's Homebrew Clang21.1.8/CommandLineTools
SDK26.2 stack. An explicitly named comparator also compiles with AppleClang.
No OPALX source fix has been applied for this independent portability issue.

The minimal source and compiler logs are retained as
`sandbox/master-merge-20261204/reproduce_set_comparator.cpp` and
`comparator-{apple,gcc,other-build,apple-named}.log`. For example:

```sh
/usr/bin/clang++ -std=c++20 -fsyntax-only \
  sandbox/master-merge-20261204/reproduce_set_comparator.cpp
/opt/homebrew/bin/g++-15 -std=c++20 -fsyntax-only \
  sandbox/master-merge-20261204/reproduce_set_comparator.cpp
```

## Earlier Lumi evidence: separate from this merge's CPU gate

The four same-GPU ABBA Track-12 runs use 400,000 fixed primaries, a 256×256×128
mesh and 1,501 steps. Max absolute y differences are 0.0239 nm old–old,
0.00163 nm November-merged–November-merged and 40.017–40.029 nm old–merged.
Thus the observed build-to-build shift is reproducible, not explained by the
observed repeat variation. Two repeats per binary on one allocation do not
establish confidence intervals or isolate source changes from dependency/build
changes. Evidence and plots remain in
`sandbox/lumi-track12-repeat-20261129/{analysis,manufactured}/`.

The smooth manufactured reference has y = 0. Electron y RMS is about 2.456 µm
old and 2.455 µm November-merged; positron y RMS is about 0.05977 and 0.05946 µm.
These established metrics include four exact input birth states alongside
13,008 recorded H5 samples; H5-only metrics are also retained. The small merge
shift does not resolve the existing y discrepancy. The combined x relative L2
error of about 0.854% masks a positron-only relative error near 123% (2.99 µm RMS).
Do not describe all trajectories as uniformly sub-percent accurate.

Ten-step Lumi controls on the same production mesh identify sampled-primary
asymmetry as the initial y-kick seed:

| Source control | First electron py/(mc) |
| --- | ---: |
| Original fixed sample | +1.9426604×10⁻⁵ |
| Reflect y and py | −1.9426604×10⁻⁵ |
| Center transverse bounds | +1.9314764×10⁻⁵ |
| Pair every source particle with its y-reflection | −1.03×10⁻¹⁸ |

The paired control uses 800,000 half-weight macroparticles with unchanged total
charge and x/z empirical marginals. The centered-bounds control changes two
extreme particles and is not a pure mesh-only intervention. Centering changes
the first kick by about 0.58%; source pairing removes it to numerical precision.
CPU controls on 1/2 ranks agree, and an independent Boris reconstruction from
the dumped fields reproduces the first momentum within 8.55×10⁻¹⁷. The fixed
random source is globally recentered but not locally reflection symmetric;
repeating that file freezes its sampling fluctuations. These observations do
not rule out later mesh errors or establish full-trajectory convergence.

Evidence: `sandbox/lumi-y-symmetry-20261130/`, especially
`lumi-smoke-analysis/{first_kicks.csv,metrics.csv,controls.png}`. The remote root
is `/flash/project_465002453/bb-y-symmetry-20261130`. Full-length reflected,
centered and paired controls were submitted as job 24128024; their full data
have not been retrieved/analyzed in the present record. Current job status was
not checked during this documentation update. Retrieve and validate that output
before claiming full-length closure; do not automatically resubmit.
