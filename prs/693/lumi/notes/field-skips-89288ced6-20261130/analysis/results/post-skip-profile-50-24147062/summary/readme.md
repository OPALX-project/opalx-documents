# Post-skip one-GPU external-field profile: completed

Job **24147062** completed with the same executable as clean skip job **24146147**, detailed timers enabled, and unchanged inputs. RF, retention, phase, longitudinal and profiling-wiring checks pass. This is the measured baseline before scratch-buffer reuse; no source optimization or rebuild occurred in this follow-up.

## Measured remaining costs

Total profiled runtime: **783.890 s/nominal turn**. Inclusive external-field time: **521.740 s/turn** (66.56% of total).

| Disjoint component scopes | s/turn | % external | % total |
| --- | --- | --- | --- |
| Fringe derivatives | 326.467 | 62.57% | 41.65% |
| FFA allocation + release | 97.564 | 18.70% | 12.45% |
| Particle frame transforms | 45.374 | 8.70% | 5.79% |
| Other FFA arithmetic | 23.118 | 4.43% | 2.95% |
| Candidate selection | 22.943 | 4.40% | 2.93% |


Allocation is **69.701 s/turn**, release **27.863**. To-local transforms are **22.127 s/turn**, to-bunch transforms **23.247**. Zero-field FFA arithmetic and the monitor pass each measure **0 s**. Real nonzero FFA, fringe, allocation/release and frame timers are positive. The fixed timer table contains the expected peer groups.

The figure `remaining-external-costs.png`/`.pdf` shows disjoint component scopes. It excludes inclusive FFA/pass parents, which overlap their children; the listed bars are not a complete partition. Aperture traversal lies outside the external-field timer. Candidate selection is conservative per element: one supported particle can select the element, after which FFA processing still covers the entire local bunch.

## Comparison with the old detailed profile

| Component | Before skips: profile24145110 [s/turn] | After skips: profile24147062 [s/turn] | Change |
| --- | --- | --- | --- |
| Fringe derivatives | 351.346 | 326.467 | -7.08% |
| FFA allocation + release | 266.086 | 97.564 | -63.33% |
| Particle frame transforms | 111.244 | 45.374 | -59.21% |
| Other FFA arithmetic | 74.741 | 23.118 | -69.07% |
| Candidate selection | 22.863 | 22.943 | +0.35% |


These are two separate instrumented runs on different allocations. Skip-parent costs overlap component costs, so they must not be added. Changes include synchronization attribution and single-run/node variation. They are not isolated kernel speedups.

## Interpretation for scratch-buffer reuse

Fringe evaluation accounts for 62.57% of remaining external time; allocation/release accounts for 18.70% (12.45% of the profiled total). The latter is the measured cost targeted by buffer reuse, not a guaranteed saving. Reuse should preserve arithmetic and initialization/overwrite contracts while avoiding per-call allocation and destruction; growth, particle count/order changes, empty ranks and execution lifetime need coverage. Avoid retaining an independent full-bunch workspace for every lattice element without a memory-use justification.

After buffer reuse, profile again to assess fringe work. The current evaluator computes derivatives before exact support rejection for every local particle. Moving the existing support predicate before derivative work or compacting supported indices can avoid that work without introducing a fringe cutoff. Kernel fusion and derivative specialization are later possibilities; linear Enge handling and compact derivative tables already exist. No scratch-buffer reuse or further skip was implemented here.

## Runtime and beam validation

The clean same-binary run is **761.171 s/turn**. The observed profiled runtime differs by +2.98%; this includes timer fences and allocation/node variation, and is not an optimization result. Use the clean run for performance comparisons.

All 131072 particles survive. Both RF-gap engineering fits and longitudinal gates pass unchanged. At turn 1: sigma_s=1.49908346164 m, sigma_E=0.600079163208 MeV. Maximum final relative coordinate-spread difference versus the clean same-binary run is 1.016e-11; maximum matched-particle RMS difference divided by baseline spread is 2.481e-09. All 49 statistics columns contain 22854 finite samples with identical sample times. No numerical tolerance was introduced or changed. These checks do not establish long-term tune convergence.

## Frozen configuration and evidence

50 π mm mrad; 131,072 macroparticles; 22,854 steps at 20 ps / 1.250048152108 nominal turns; 128×128×763 full-ring mesh (about 128 cells across the 12 m bunch); 2D5 batch 128; two 60 kV gaps; 0.6 MeV rms initial spread; MAX_Y_POWER=5. One MPI rank, one GPU, 7 CPUs/task, 64 GiB, OMP/BLAS threads=1. Same tested HIP build 24146146 (35 MPI launches PASS on 1/2/4 ranks) as clean job 24146147. `OPALX_PROFILE_EXTERNAL_FIELDS=1` is the only runtime-mode change. Root inputs and workflow hashes, executed deck/metadata bytes, source/binary hashes and input snapshot hashes are verified.

Source fingerprint: `3f9d2dfc266b0144a1ef3ba5ec2343367af534af4ae8d83fe9d5d847b3a93764`.
Executable SHA256: `cab5ab1b2bba9ed6cf3cf51527e419290e2b5c6eff0d35ccb5fdb2e405b10d8e`.

Remote campaign root: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/field-skips-89288ced6-20261130`.
Run: `emittance-50/outputs/smok-24147062`.
Workflow: `post-skip-profile-20261130/`.
Results: `analysis/results/post-skip-profile-50-24147062/`.

Producer evidence hashes are verified after collection; `collection-receipt.json` records counts/archive hash. Raw HDF5/stat files remain on LUMI, with hashes in `raw-evidence-index.json`. The local evidence includes native timings, all stage ranks, same-binary clean reference, RF and longitudinal figures, full particle/statistics comparisons, validated build/test logs and run provenance.

## Reproduce analysis

```bash
cd /Users/adelmann/git/opalx
/Users/adelmann/.venv-h6/bin/python output/prab-post-skip-profile-20261130/analyse.py
/Users/adelmann/.venv-h6/bin/python output/prab-post-skip-profile-20261130/write_report.py
```

`run.sbatch`, `request.json` and `workflow.sha256` preserve the run definition. `validate_profile.py` runs under existing CrayPython 3.11.7 dependencies after direct srun. `submit_remote.py` is idempotent and submits only once. The workflow runs only this 50 case; it does not submit production or 70/90 runs. No commits or pushes performed.
