# Geometry profile (instrumentation only)

| Phase (s/nominal turn) | 50 | 70 | 90 |
|---|---:|---:|---:|
| 2D5 Path Transform | 0.7357 | 0.7564 | 0.7185 |
| 2D5 Segments | 0.3970 | 0.4025 | 0.3877 |
| 2D5 Hierarchy | 150.6342 | 150.3942 | 150.1542 |
| 2D5 Project First | 6.7237 | 6.9581 | 7.0773 |
| 2D5 Project Post | 5.6678 | 5.8342 | 5.9054 |

All three unchanged smoke cases passed RF gaps, retention and longitudinal checks.
131072 particles,22854steps,2MPI/2GPU; same128x128x763mesh,20psstep,batch128.
Hierarchy contains prefix/tree construction; both projections include any view resizing.
Path transformation is outside Geometry; post-projection is also inside Migration.
Timers add synchronization overhead. Smoke diagnostics are every step; production diagnostics are every1000steps.
No production or optimisation runs were submitted.
