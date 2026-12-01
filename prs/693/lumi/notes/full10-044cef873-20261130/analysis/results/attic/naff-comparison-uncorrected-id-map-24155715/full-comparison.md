# Full 10-turn optimized RF comparison

Optimized one-GPU build versus original RF and previous merged-master two-GPU production. Physics inputs and full-record NAFF estimator unchanged; hardware/rank differences are labeled, not an isolated same-allocation software speedup.

| Emittance | Zhou ΔQx | Zhou ΔQy hull (approx.) | Original RF ΔQx | Original RF ΔQy | Previous merged-master ΔQx | Previous merged-master ΔQy | Optimized ΔQx | Optimized ΔQy | Previous merged-master s/turn (2 GPUs) | Optimized s/turn (1 GPU) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | -0.491300 | -0.533332 | -0.521992 | -0.549662 | -0.521992 | -0.549662 | -0.532443 | -0.533958 | 1186.000 | 309.200 |
| 70 | -0.350500 | -0.383954 | -0.389521 | -0.391268 | -0.389521 | -0.391268 | -0.372919 | -0.388279 | 1197.000 | 311.200 |
| 90 | -0.263600 | -0.300967 | -0.325951 | -0.342211 | -0.325951 | -0.342211 | -0.302156 | -0.298901 | 1185.000 | 311.500 |

Maximum tune depression is minimum accepted Q minus Q0 in |initial s|<0.15 m; Q0=(3.23315506744,2.81321635039). Same full-record DBA NAFF/Hann order 2 and acceptance cuts. Zhou horizontal PIC values use the reported paper bare Qx=3.233; vertical values are approximate visible-hull estimates using paper Qy=2.813. 131072 macroparticles per case. Runtime includes startup and diagnostics; previous merged-master allocation was two GPUs/ranks and optimized allocation is one.
