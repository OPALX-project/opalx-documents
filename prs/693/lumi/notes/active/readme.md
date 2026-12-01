# PRAB benchmark: RF inputs prepared, no runs submitted

The same three active folders emittance-50/,emittance-70/,emittance-90/ and the same input filenames are retained. Tracking inputs now include two 60 kV RF gaps and0.6 MeV rms kinetic-energy spread. Common lattice.in retains the magnetic lattice and defines the locally validated RF prototype; COF rings remain magnetic-only. Shared parent particle files have the same names and now contain the finite-spread, dispersion-aware KV ensembles.

All three cases retain131072 particles,0.02 ns,128x128x763 mesh, charge and FFT2D5 ORIGINAL/PIPEMODE NONE (longitudinal self-fields off). Source energy-dependent closed orbit and Twiss parameters preserve the specified geometric betatron emittances; projected beam moments include dispersion.

Smoke inputs cover 1.25 turns to encounter both RF gaps. Production and negligible-charge controls remain ten turns. No jobs were submitted or OPALX executed. Before production, check smoke particle retention, RF center crossings/phase, longitudinal moments and performance; choose a wall limit from measured RF runtime. Current launchers and binary links were not changed.

Inputs remain human readable, CALL ../lattice.in and read ../emittance-XX-particles.dat. Each run still writes into outputs/. Timing uses OPALX timing.dat and direct srun. Analysis remains in analysis/; new source-label arrays append initial delta_E while retaining IDs, source rows, initial s and normalized actions. Eight standard tune stations are unchanged; two RF center probes are added.

Prior inputs, metadata, particles, labels and checksums: attic/before-rf-60kv-20261127/. Completed outputs and historical comparison data are retained. New static provenance: analysis/rf-input-preparation-20261127.json. This input change does not validate the collective RF cases or identify Zhou's exact production6D settings.
