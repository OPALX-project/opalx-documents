#!/usr/bin/env python3
"""Write the measured post-skip profile report from validated evidence."""
from pathlib import Path
import json
import pandas as pd
R=Path(__file__).resolve().parent;s=json.loads((R/'cost-summary.json').read_text());job=s['profile_job']
e=R/'evidence/analysis/results'/('post-skip-profile-50-%s'%job)
a=json.loads((e/'profile-validation.json').read_text());assert a['status']=='PASS'
c=pd.read_csv(R/'remaining-costs.csv');comparison=pd.read_csv(R/'profile-comparison.csv')
st=pd.read_csv(e/'statistics-comparison.csv')
def table(headers,rows):
 return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+''.join('| '+' | '.join(map(str,row))+' |\n'for row in rows)
rows=[(q.component,f'{q.s_per_turn:.3f}',f'{q.percent_external:.2f}%',f'{q.percent_main:.2f}%')for q in c.itertuples()]
oldrows=[(q.component,f'{q.pre_skip_profile_s_per_turn:.3f}',f'{q.post_skip_profile_s_per_turn:.3f}',f'{q.change_percent:+.2f}%')for q in comparison.itertuples()]
fringe=c[c.component=='Fringe derivatives'].iloc[0];buffers=c[c.component=='FFA allocation + release'].iloc[0]
text=f'''# Post-skip one-GPU external-field profile: completed

Job **{job}** completed with the same executable as clean skip job **24146147**, detailed timers enabled, and unchanged inputs. RF, retention, phase, longitudinal and profiling-wiring checks pass. This is the measured baseline before scratch-buffer reuse; no source optimization or rebuild occurred in this follow-up.

## Measured remaining costs

Total profiled runtime: **{s['profile_main_s_per_turn']:.3f} s/nominal turn**. Inclusive external-field time: **{s['profile_external_s_per_turn']:.3f} s/turn** ({100*s['profile_external_s_per_turn']/s['profile_main_s_per_turn']:.2f}% of total).

{table(['Disjoint component scopes','s/turn','% external','% total'],rows)}

Allocation is **{s['allocation_s_per_turn']:.3f} s/turn**, release **{s['release_s_per_turn']:.3f}**. To-local transforms are **{s['frame_to_local_s_per_turn']:.3f} s/turn**, to-bunch transforms **{s['frame_to_bunch_s_per_turn']:.3f}**. Zero-field FFA arithmetic and the monitor pass each measure **0 s**. Real nonzero FFA, fringe, allocation/release and frame timers are positive. The fixed timer table contains the expected peer groups.

The figure `remaining-external-costs.png`/`.pdf` shows disjoint component scopes. It excludes inclusive FFA/pass parents, which overlap their children; the listed bars are not a complete partition. Aperture traversal lies outside the external-field timer. Candidate selection is conservative per element: one supported particle can select the element, after which FFA processing still covers the entire local bunch.

## Comparison with the old detailed profile

{table(['Component','Before skips: profile24145110 [s/turn]',f'After skips: profile{job} [s/turn]','Change'],oldrows)}

These are two separate instrumented runs on different allocations. Skip-parent costs overlap component costs, so they must not be added. Changes include synchronization attribution and single-run/node variation. They are not isolated kernel speedups.

## Interpretation for scratch-buffer reuse

Fringe evaluation accounts for {fringe.percent_external:.2f}% of remaining external time; allocation/release accounts for {buffers.percent_external:.2f}% ({buffers.percent_main:.2f}% of the profiled total). The latter is the measured cost targeted by buffer reuse, not a guaranteed saving. Reuse should preserve arithmetic and initialization/overwrite contracts while avoiding per-call allocation and destruction; growth, particle count/order changes, empty ranks and execution lifetime need coverage. Avoid retaining an independent full-bunch workspace for every lattice element without a memory-use justification.

After buffer reuse, profile again to assess fringe work. The current evaluator computes derivatives before exact support rejection for every local particle. Moving the existing support predicate before derivative work or compacting supported indices can avoid that work without introducing a fringe cutoff. Kernel fusion and derivative specialization are later possibilities; linear Enge handling and compact derivative tables already exist. No scratch-buffer reuse or further skip was implemented here.

## Runtime and beam validation

The clean same-binary run is **{s['clean_main_s_per_turn']:.3f} s/turn**. The observed profiled runtime differs by {s['profile_to_clean_time_change_percent']:+.2f}%; this includes timer fences and allocation/node variation, and is not an optimization result. Use the clean run for performance comparisons.

All 131072 particles survive. Both RF-gap engineering fits and longitudinal gates pass unchanged. At turn 1: sigma_s={a['result']['turn1_longitudinal']['sigma_s_m']:.12g} m, sigma_E={a['result']['turn1_longitudinal']['sigma_E_MeV']:.12g} MeV. Maximum final relative coordinate-spread difference versus the clean same-binary run is {s['maximum_relative_final_spread_difference']:.3e}; maximum matched-particle RMS difference divided by baseline spread is {s['maximum_rms_particle_delta_over_reference_std']:.3e}. All {len(st)} statistics columns contain {int(st.samples.iloc[0])} finite samples with identical sample times. No numerical tolerance was introduced or changed. These checks do not establish long-term tune convergence.

## Frozen configuration and evidence

50 π mm mrad; 131,072 macroparticles; 22,854 steps at 20 ps / {s['nominal_turns']:.12f} nominal turns; 128×128×763 full-ring mesh (about 128 cells across the 12 m bunch); 2D5 batch 128; two 60 kV gaps; 0.6 MeV rms initial spread; MAX_Y_POWER=5. One MPI rank, one GPU, 7 CPUs/task, 64 GiB, OMP/BLAS threads=1. Same tested HIP build 24146146 (35 MPI launches PASS on 1/2/4 ranks) as clean job 24146147. `OPALX_PROFILE_EXTERNAL_FIELDS=1` is the only runtime-mode change. Root inputs and workflow hashes, executed deck/metadata bytes, source/binary hashes and input snapshot hashes are verified.

Source fingerprint: `{s['source_fingerprint']}`.
Executable SHA256: `{s['binary_sha256']}`.

Remote campaign root: `/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/field-skips-89288ced6-20261130`.
Run: `emittance-50/outputs/smok-{job}`.
Workflow: `post-skip-profile-20261130/`.
Results: `analysis/results/post-skip-profile-50-{job}/`.

Producer evidence hashes are verified after collection; `collection-receipt.json` records counts/archive hash. Raw HDF5/stat files remain on LUMI, with hashes in `raw-evidence-index.json`. The local evidence includes native timings, all stage ranks, same-binary clean reference, RF and longitudinal figures, full particle/statistics comparisons, validated build/test logs and run provenance.

## Reproduce analysis

```bash
cd /Users/adelmann/git/opalx
/Users/adelmann/.venv-h6/bin/python output/prab-post-skip-profile-20261130/analyse.py
/Users/adelmann/.venv-h6/bin/python output/prab-post-skip-profile-20261130/write_report.py
```

`run.sbatch`, `request.json` and `workflow.sha256` preserve the run definition. `validate_profile.py` runs under existing CrayPython 3.11.7 dependencies after direct srun. `submit_remote.py` is idempotent and submits only once. The workflow runs only this 50 case; it does not submit production or 70/90 runs. No commits or pushes performed.
'''
(R/'README.md').write_text(text)
print(text)
