# Optimised geometry profile

| Phase (s/nominal turn) | 50 | 70 | 90 |
|---|---:|---:|---:|
| 2D5 Path Transform | 0.7194 | 0.7416 | 0.7332 |
| 2D5 Segments | 0.4081 | 0.4190 | 0.4140 |
| 2D5 Hierarchy | 3.3615 | 3.3775 | 3.3391 |
| 2D5 Project First | 6.7325 | 6.8813 | 7.1461 |
| 2D5 Project Post | 5.5446 | 5.7462 | 6.0294 |

All three unchanged smoke cases passed RF gaps, retention and longitudinal checks.
131072 particles,22854steps,2MPI/2GPU; same128x128x763mesh,20psstep,batch128.
Hierarchy contains prefix/tree construction; both projections include any view resizing.
Path transformation is outside Geometry; post-projection is also inside Migration.
Timers add synchronization overhead. Smoke diagnostics are every step; production diagnostics are every1000steps.
Only short profiles were run; no production was submitted.
