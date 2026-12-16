# CSNS-FFA comparison for the OPALX paper

Study root: `/flash/project_465002453/opalx-paper-ffa`.
Each figure/table directory owns exactly one `submit.sbatch` and one `analyze.py`. Submit from that directory with `sbatch submit.sbatch`; the script uses its explicit working directory. Analyses read only completed, validated runs. Generated outputs stay inside the owning directory. Shared immutable inputs and frozen executables are in `common/`; hashes and origins are in `common/manifest.json`.

| Directory | Deliverable | Scope |
|---|---|---|
| table-01-models | Parameters and model differences | Explicit OPALX / public PyFFA / unconfirmed production settings |
| figure-01-optics | Closed-orbit and full-tune energy scan | Native COF versus independent polar equations; not a native PyFFA run |
| table-02-field-checks | Native field verification | Analytical/direct-convolution tests on 1/2 GPU ranks; direct PyFFA frozen-snapshot comparison remains open |
| figure-02-tune-footprints | Three emittances, RF on/off, Zhou hull | New pairs share initial 6D particles; published hull is qualitative |
| figure-03-convergence | Equal-window fits and timestep pilot | Fixed fit length/discard study, plus native one-turn timestep/mesh pilots; one turn is not tune convergence |
| figure-04-longitudinal | Longitudinal moments with RF and transverse SC | RF on/off, longitudinal self-fields off; finite-disk comparison not yet implemented |
| table-03-performance | Matched 1/2-GCD timing | Reanalysis of completed matched short experiment; no claimed PyFFA speedup |

Build the standalone CSNS-FFA document from the study root.

```sh
mkdir -p output/pdf
latexmk -pdf -outdir=output/pdf tex/csns-ffa.tex
```

The document uses the tune-footprint figure and matched PyFFA beam-moment figure from their study directories.

Production defaults: 300 MeV; 131072 particles; emittances 50,70,90 pi mm mrad; 128x128x763; dt=20 ps; batch128; MAX_Y_POWER=5; 10 nominal turns. RF on uses two60kV gaps; RF off disables these fields but retains identical initial particles and energy spread. MPI GPU IPC is off, one MPI rank per GCD. No long 100/128-turn reruns.

Do not mix the fresh matched RF-off cases with historical zero-energy-spread RF-off data. Published hulls and analytical checks are explicitly distinguished from cross-code trajectories. Native timers are retained for provenance; the private scaling candidate is used only in its existing timing reanalysis, not new production.

The campaign is already submitted. Consult `state.json` before submitting again. Submission scripts preserve existing run directories and refuse to overwrite them. Reprocess completed results with the owning `analyze.py`; the optics submission also supports `MODE=analyze` and the documented finite-difference refinement uses `MODE=refine`. The footprint script uses `MODE=smoke`, `MODE=production` and `MODE=combine`, with the same submission file throughout.

Initial results: all seven native closed orbits converge. The 300 MeV full tunes agree with the independent polar equations within3.3e-9, and one/two-rank tunes agree within5e-14. Original450/600MeV FD=1e-6m matrices fail the unit-circle criterion; their full tunes are unavailable. Job24254112 tests larger FD perturbations without changing the stability tolerance. The original partial optics figure is retained separately and is not included as the completed paper figure.
