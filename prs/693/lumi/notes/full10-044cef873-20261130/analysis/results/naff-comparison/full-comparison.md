# Full 10-turn RF benchmark: input-row-corrected comparison

Optimized one-GPU build versus original RF and previous merged-master two-GPU production. Physics inputs and full-record NAFF estimator unchanged; hardware/rank differences are labeled, not an isolated same-allocation software speedup.

One-rank native id equals input source_row. Preserve native id and attach reference_id from the immutable two-rank labels. Pair previous runs by source_row.

| Emittance | Zhou ΔQx | Zhou ΔQy hull (approx.) | Previous merged-master ΔQx | Previous merged-master ΔQy | Optimized ΔQx | Optimized ΔQy | Previous s/turn (2 GPUs) | Optimized s/turn (1 GPU) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | -0.491300 | -0.533332 | -0.521992 | -0.549662 | -0.521992 | -0.549662 | 1186.000 | 309.200 |
| 70 | -0.350500 | -0.383954 | -0.389521 | -0.391268 | -0.389521 | -0.391268 | 1197.000 | 311.200 |
| 90 | -0.263600 | -0.300967 | -0.325951 | -0.342211 | -0.325951 | -0.342211 | 1185.000 | 311.500 |

131072 particles per case. Full 79–81 spatial records, same DBA NAFF 2.1.1/Hann order 2, acceptance cuts and maximum core depression in |initial s|<0.15 m. No frequency refitting or tolerance changes in the ID-map correction. Q0=(3.23315506744,2.81321635039); paper Qx=3.233, Qy=2.813. The paper vertical boundary is a digitized approximate hull. Runtime includes startup and diagnostics; hardware differs as labeled. The superseded ID-mismatched comparison is archived and must not be used.
