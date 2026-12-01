# Merged-master RF benchmark versus previous RF runs

Combined merged OPALX/IPPL plus preserved count-exchange changes; not an isolated optimisation speedup. Same RF physics inputs, allocation, native timing scope and full-record NAFF estimator.

| Emittance | Previous s/turn | New s/turn | Speedup | Previous ΔQx | New ΔQx | Previous ΔQy | New ΔQy |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | 1200.000 | 1186.000 | 1.012x | -0.521992 | -0.521992 | -0.549662 | -0.549662 |
| 70 | 1192.000 | 1197.000 | 0.996x | -0.389521 | -0.389521 | -0.391268 | -0.391268 |
| 90 | 1185.000 | 1185.000 | 1.000x | -0.325951 | -0.325951 | -0.342211 | -0.342211 |

131072 macroparticles; all available 79–81 spatial records from ten reference turns, no discard/padding; same normalized complex signals, Hann order2, coherence/phase/edge cuts and maximum-depression statistic in |initial s|<0.15 m. Same bare reference tunes used for both builds. Native mainTimer wall maximum includes startup/diagnostics. Paired/common-ID diagnostics and footprint PDFs accompany this table.
