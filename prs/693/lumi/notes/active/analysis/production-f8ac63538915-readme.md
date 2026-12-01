# Updated PR #693 production and local school validation

Commit f8ac635389152f906f0df022978e6a834e671ba0. Local school run: completed; see school-one-cpu/README.md and validation.json.

LUMI source /flash/project_465002453/opalx-pr693/src; incremental build /flash/project_465002453/opalx-pr693/build-e5f18a4923c8. Build24039420 passed35TPS+10physics tests. Versioned executable bin/opalx-production-f8ac63538915 SHA cf61045331591c77b477476280790a1806159e6ebb8ead05f5f7f7af25e9ca3c; previous active binary preserved. Three production jobs50:24039424,70:24039425,90:24039426. Ten turns182825steps each,131072particles .02ns,128x128x763full-ring grid (~128cells across bunch). Production inputs unchanged. 24h wall allowance. Output BASE/emittance-XX/outputs/prod-JOBID, BASE=/flash/project_465002453/2d5-PRAB-PAPER.

Analysis job24039716 depends afterok on all three production jobs; on small-g because account permits no small CPU jobs (MaxSubmitJobs=0). SingleCPU analysis, minimal one-GPU allocation required by partition. Checks steps/particles/finite records/provenance, fits eight turns after first two using existing estimator and quality filters. Reports maximum tune depression (minimum accepted tune), not median; central |initial s|<0.15m and0.25m slices. Uses independent polar optics with previouslyvalidated native bare tunes; no new zero-current runs. Approximate digitized paper footprint hull shown. PaperPIC horizontal tunes2.7417/2.8825/2.9694 relativebare3.233; no numericalverticalcorePIC providedintext.

Result directory on LUMI: BASE/analysis/results/production-f8ac63538915, pending production completion. Files: paper-comparison.csv,comparison-summary.json,README.md,emittance-XX/space-charge-tunes.csv,max-depression-slices.csv,paper-comparison.pdf/png. Analysis stdout results/production-analysis-24039716.log.

Manual reanalysis after successful completion:
```bash
cd /flash/project_465002453/2d5-PRAB-PAPER/analysis
export PYTHONPATH="$PWD:$PWD/python-deps"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
~/.venv-h6/bin/python analyze_production_f8.py
```
Max shift is sensitive to accepted sample size/fit quality and is our analysis choice; paper's exact statistic unknown. Longitudinal self fields disabled, zero-current-optics KV launch, full-ring mesh: these assumptions remain. No numerical-convergence claim.
