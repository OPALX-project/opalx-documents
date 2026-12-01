# Optimized full-ten-turn RF benchmark

Optimized one-GPU build versus original RF and previous merged-master two-GPU production. Physics inputs and full-record NAFF estimator unchanged; hardware/rank differences are labeled, not an isolated same-allocation software speedup.

| Emittance | Previous s/turn | New s/turn | Speedup | Previous ΔQx | New ΔQx | Previous ΔQy | New ΔQy |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | 1200.000 | 309.200 | 3.881x | -0.521992 | -0.532443 | -0.549662 | -0.533958 |
| 70 | 1192.000 | 311.200 | 3.830x | -0.389521 | -0.372919 | -0.391268 | -0.388279 |
| 90 | 1185.000 | 311.500 | 3.804x | -0.325951 | -0.302156 | -0.342211 | -0.298901 |

131072 macroparticles; all available 79–81 spatial records from ten reference turns, no discard/padding; same normalized complex signals, Hann order2, coherence/phase/edge cuts and maximum-depression statistic in |initial s|<0.15 m. Same bare reference tunes used for both builds. Native mainTimer wall maximum includes startup/diagnostics. Paired/common-ID diagnostics and footprint PDFs accompany this table.
