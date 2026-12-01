# Whole-tracker / Poisson profile, 30 November 2026

Completed LUMI build/test **24150280**, whole profile **24150282** and unprofiled companion **24150636**. Both run the unchanged 50 pi mm mrad RF input on one MPI rank/GPU: 131,072 particles, 22,854 steps / 1.250048152108 nominal turns, 20 ps step, 128 x 128 x 763 full-ring mesh, batch capacity 128, two 60 kV gaps and 0.6 MeV rms initial energy spread. MAX_Y_POWER=5. These are short profiles, not new production or tune-footprint runs.

Main runtime: **464.14 s/nominal turn with full profiling**, **416.54 s/nominal turn with both opt-in profilers disabled**. Includes startup/warmup. The profiling/clean difference combines added fences with single-run/node variation; it is not an optimization speedup. Existing native 2D5 phase timers retain their pre-existing fences in both runs.

![Completed-device tracker and Poisson costs](whole-profile.png)

| Adjacent tracker phase | s/nominal turn | % main | Timer calls |
|---|---:|---:|---:|
| External fields | 164.554 | 35.45 | 22854 |
| Space charge (with setup) | 133.515 | 28.77 | 22854 |
| Apertures | 99.836 | 21.51 | 22854 |
| Native probe observation | 45.910 | 9.89 | 22854 |
| Statistics + logging | 7.414 | 1.60 | 22854 |
| Step control/emission | 3.491 | 0.75 | 68562 |
| Probe file saving | 2.697 | 0.58 | 22854 |
| Kick + second drift | 2.123 | 0.46 | 22854 |
| Reference + frame update | 1.520 | 0.33 | 22854 |
| First drift | 1.354 | 0.29 | 22854 |
| Step transitions / residual | 0.429 | 0.09 | 22854 |
| End-step bookkeeping | 0.090 | 0.02 | 22854 |
| Spin first half | 0.032 | 0.01 | 22854 |
| Global processes | 0.031 | 0.01 | 22854 |
| Outliers/losses | 0.026 | 0.01 | 22854 |
| Boundary preparation | 0.000 | 0.00 | 0 |

Inclusive inner-loop steps total 463.022 s/turn. Their child scopes leave 0.429 s/turn for transitions and residual work. Setup is 0.918, final output 0.041, and main time outside execute's setup/loop/final scopes 0.161 s/turn. Parent and child values must not be added together.

| Poisson substage | s/nominal turn | Scope |
|---|---:|---|
| FFT forward + inverse | 29.071 | Physical solves |
| First electric-grid clear | 11.184 | Physical solves |
| Second electric-grid clear | 11.184 | Includes warmup |
| Physical tail planning | 11.008 | Physical solves |
| Source packing | 7.113 | Physical solves |
| Field extraction | 5.424 | Physical solves |
| Occupancy scan | 4.503 | Physical solves |
| Green multiplication | 3.481 | Physical solves |
| Full-capacity planning | 1.441 | Includes warmup |
| Occupancy flags allocation/reset | 1.016 | Physical solves |
| Occupancy host copy | 0.421 | Physical solves |
| Occupied-slice upload | 0.404 | Includes warmup |
| Field ghost update | 0.351 | Physical solves |
| Green spectrum copy | 0.350 | Includes warmup |
| Occupied-slice host selection | 0.046 | Physical solves |

The physical Poisson parent is 86.397 s/turn. Its plan-remainder construction costs **11.008 s/turn in 1908 calls**. The full-capacity plan is constructed once in forced zero-source warmup. Buffer/initial plans also occur in warmup; these and the extra warmup batch in reset/upload/Green timers are kept distinct from a physical-solve partition. FFT stages include their transposes and fences.

| Batch plane count | Executions including warmup | Plan cache misses |
|---|---:|---:|
| 1 | 14205 | 954 |
| 2 | 8649 | 954 |
| 128 | 22855 | 1 |

Source findings to interpret these measurements: the row cache keeps the full-capacity plan and current tail only, so changes of tail size can trigger reconstruction; the electric grid is cleared by both the outer Poisson path and batch solve; native probes scan all particles once per plane. These behaviors were measured without changing any of them. General optimizations should preserve geometry, field expansion, empty-slice behavior, loss checks, probe interpolation and complete output records.

| Beam comparison against scratch-reuse job 24148547 | Profile | Clean |
|---|---:|---:|
| Particles retained | 131072 | 131072 |
| Largest relative final coordinate/momentum width change | 2.58749e-12 | 5.06273e-12 |
| Largest RMS matched-particle difference / baseline width | 2.26117e-09 | 2.50122e-09 |
| Largest emittance history difference / baseline maximum | 1.80851e-11 | 1.40831e-11 |

Both RF-gap/longitudinal engineering checks pass. No physics input, field formula, mesh, timestep, output cadence or numerical tolerance changed. This short test does not establish long-term tune convergence.

**Tests:** 71 local and 71 HIP MPI launches at 1/2/4 ranks, profiling off/on, with the explicitly filtered known baseline failure below; six local real tracker checks verify actual PROBE and MONITOR records, particle retention and timer wiring. The helper tests also cover exception cleanup, inactive scopes, independent tracking/external switches and batch hit/miss accounting.

**Known baseline failure retained:** `TestCyclotronProbe.ClippedCrossingsAdvanceHistoryWithoutConsumingPassages` fails with profiling off and on before filtering. Its test and scalar headers are byte-identical to the frozen baseline. The final fixture crossing interpolates zero forward momentum, whereas the observer requires positive momentum. Only this one case is filtered; the other 13 native probe tests pass. Original failed logs, source hashes and explanation are under `known-baseline-failure/`. Neither the user-owned fixture nor probe physics was altered.

**Implementation:** nine files listed in `changed-files.json`; review patch `task.patch`. New fixed-name timers are controlled by `OPALX_PROFILE_TRACKING=1`; no new registration, fences or histogram updates when disabled. Existing `OPALX_PROFILE_EXTERNAL_FIELDS` remains independent. Documentation: `unit_tests/Algorithms/TrackingProfiling.md` in the repository. No commits or pushes.

Remote campaign: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/whole-profile-89288ced6-20261130`. Source fingerprint `3a7710b4161d0b42cd038a554eae33d270ccbd36a15ccfadb913c90f07545073`; executable SHA256 `30b83334cfa50ad6e0fd11562b6f1e85055c941f024726c5f804233538752373`. Frozen source derives from the scratch-reuse baseline plus only these timer/test/doc overlays; all 22 input hashes match. Raw particle/stat files remain on LUMI; the local evidence archive contains reports, native timing/logs, source overlays and hash references.

Reproduce the local analysis after evidence collection:

```bash
/Users/adelmann/.venv-h6/bin/python output/prab-whole-profile-20261130/analyse.py
/Users/adelmann/.venv-h6/bin/python output/prab-whole-profile-20261130/write_report.py
```

The new timers account for 99.91% of inclusive step time. Apertures, rather than scalar reference propagation or ordinary file writing, explain most of the previously unassigned runtime. Aperture frames cost 70.29 s/turn in 1,643,506 transforms, aperture marking 24.57, and lookup 1.95. Reference advance is only 0.37 and reference-frame update 1.03 s/turn. Output moments, field sampling, writing and logs cost approximately 4.04, 0.31, 2.17 and 0.75 s/turn respectively.

There are **10 native observers: eight tune stations and two RF-gap stations**. Their kernel timer records **228,560 observations**, including setup and the initial segment refresh. Probe kernels cost 36.73 s/turn, transfers 4.34, counter resets 2.85, host record creation 0.45 and validation 0.28. These child totals include the two initial endpoints, while Trk probes covers accepted steps only.

**Recommended order:** first remove whole-bunch R/P/E/B round trips from aperture checks by evaluating transformed positions in registers, preserving element-specific aperture dispatch, supports, loss masks and actual deletion behavior. Its 70.29 s/turn is measured scope cost, not a promised saving. Next remove one redundant electric-grid clear under a clearly owned reset contract and retain a memory-bounded cache of remainder FFT plans. The histogram has 954 misses each for tail sizes 1 and 2, whereas the full batch plan is built once. A general bounded cache avoids specifying lattice-dependent tail sizes or padding every tiny remainder to a full batch. Then consider sharing endpoint conversion and reductions across probe planes while preserving every observation and record. Fringe/field fusion remains a separate larger change. No optimization has been implemented in this profiling task.

For context, scratch-reuse baseline job 24148547 reported 407.26 s/turn with external profiling only. This run reports 464.14 with both profilers and 416.54 with both opt-in profilers off. These are different instrumentation scopes and nodes; they do not establish a speed regression or improvement.

The first clean launch 24150283 stopped before OPALX because two concurrent launches raced to create a shared input symlink. After verifying both links resolve to the frozen input files, clean job 24150636 was submitted and passed. The original failed launch log is retained. The staging generator now prepares those links before parallel launches. A generic native-timer reader was also selected for clean validation before either run completed. Neither correction altered simulation code, binary or inputs.

| Tracker child scope (overlaps its parent) | s/nominal turn | Calls |
|---|---:|---:|
| Ref advance | 0.367 | 22854 |
| Ref frame | 1.034 | 22854 |
| Apt query | 1.952 | 22854 |
| Apt frames | 70.285 | 1643506 |
| Apt mark | 24.567 | 821753 |
| Out moments | 4.041 | 45710 |
| Out fields | 0.311 | 22856 |
| Out write | 2.166 | 22856 |
| Out log | 0.746 | 22854 |
| Probe reset | 2.846 | 228560 |
| Probe kernel | 36.727 | 228560 |
| Probe validate | 0.280 | 228560 |
| Probe copy | 4.344 | 228560 |
| Probe records | 0.447 | 228560 |

Observed recorder count: ten planes and two initial endpoints. Archive checksum and all 159 producer file hashes passed verification.
