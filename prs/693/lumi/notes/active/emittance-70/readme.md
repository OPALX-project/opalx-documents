# emittance-70: RF inputs prepared, not executed

The existing input filenames now select two 60 kV gaps (120 kV/turn),0.6 MeV rms kinetic-energy spread and the same 70pi mm mrad KV betatron emittance. Same131072 particles,0.02 ns,128x128x763 mesh, original charge, FFT2D5 ORIGINAL and PIPEMODE=NONE. Longitudinal self-fields stay off.

- `emittance-70-smok.in` is now a 1.25 turn smoke (22854 nominal steps), rather than 32 startup steps. Both RF gaps have center probes `rf-gap-0.h5`/`rf-gap-1.h5`.
- Production remains ten turns; zero-current remains the same ten-turn negligible-charge control with identical RF and particle ensemble.
- `emittance-70-cof.in` is unchanged and uses the magnetic ring only; it still contains no TRACK/RUN.
- Existing input/particle/label files were backed up byte-for-byte in `../attic/before-rf-60kv-20261127/`. Completed run outputs were not changed.

No OPALX or Slurm job was run by this update. The next stage is smoke diagnostics, followed by production only if they pass. RF boundary substeps can change runtime; size the production wall limit after the smoke. The existing executable links and launcher's wall limits are unchanged; no rebuild was performed.

The two-gap field definitions match the local validated prototype:0.05 m hard edges,1.2 MV/m,2.734856345 MHz and arrival-time-calibrated phases. This is not a fitted claim of Zhou's complete initial6D beam or Gaussian gap map. Metadata and static checks are in `../analysis/rf-input-preparation-20261127.json`. Timing continues to use native timing.dat through direct srun.
