# Ordered-prefix / parallel-level optimisation versus instrumented baseline

| Emittance | Hierarchy baseline → new (s/turn) | Geometry baseline → new | Solver baseline → new | Total baseline → new |
|---:|---:|---:|---:|---:|
| 50 | 150.634 → 3.361 | 162.954 → 16.151 | 323.988 → 175.193 | 1216.753 → 1063.959 |
| 70 | 150.394 → 3.377 | 163.754 → 16.591 | 326.867 → 178.873 | 1223.953 → 1075.159 |
| 90 | 150.154 → 3.339 | 163.674 → 17.095 | 320.948 → 177.913 | 1209.553 → 1069.559 |

All unchanged RF/retention/longitudinal gates passed; all131072 IDs matched at the final identical time.
Full particle-by-ID and statistics-series differences are in the supporting CSV/JSON files.
Same five timers, frozen inputs, hardware allocation and short smoke diagnostics. Single runs per case; speed ratios are measured comparisons, not repeated-run confidence intervals.
Unchanged RF/retention/longitudinal gates plus quantitative differences; no new numerical tolerances or cross-build acceptance thresholds were introduced.
