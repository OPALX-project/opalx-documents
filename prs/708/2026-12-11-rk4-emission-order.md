# Collective RK4 emission order in the Gamma-Gamma injector

The solve-before-emission control reproduces the archived old RK4 curves. The maximum relative difference over the matched stations is below \(1.5\times10^{-9}\%\) for each of the three observables. This isolates the emittance change between the two RK4 implementations to the emission/solve order for this deck.

At 17 m the ordering changes the emittance deviations by 1.87 and 1.81 percentage points, and the RMS energy-spread deviation by 0.047 percentage points. Solve-first gives an RMS spread of 69.264 keV against ASTRA’s 73.549 keV, leaving a 4.285 keV gap. The order has a larger local effect on energy spread near \(s=0.506\) m, where it changes the deviation by 1.51 percentage points. The origin of the exit spread gap remains open.

| Observable at 17 m | ASTRA | Old RK4 | Port, solve first | Port, birth first |
| --- | ---: | ---: | ---: | ---: |
| \(\epsilon_x\) (mm mrad) | 1.89720 | 1.86267 | 1.86267 | 1.89817 |
| \(\epsilon_y\) (mm mrad) | 1.93750 | 1.89287 | 1.89287 | 1.92797 |
| RMS \(dE\) (keV) | 73.549 | 69.264 | 69.264 | 69.229 |
| \(\epsilon_x\) deviation | — | −1.820% | −1.820% | +0.051% |
| \(\epsilon_y\) deviation | — | −2.304% | −2.304% | −0.492% |
| \(dE\) deviation | — | −5.827% | −5.827% | −5.874% |

## Method and checks

The Mac Release/OpenMP run used two MPI ranks and two threads per rank, the fixed 10,000-particle cathode source (−1 nC), fresh 30 × 135 r–z solves, `MINBINEMITTED=10`, and cathode images off. The deck, source, 19 field maps, and step replay matched the birth-first control byte for byte. The isolated executable moves the solve before insertion. Newborns start with zero self-field in that step, and the population gate sees the pre-birth count. The four RK stages and the solver implementation are shared by both builds. These effects of changing the order are measured together.

All 10,000 macroparticles were retained after emission. The run logged 58,209 solves, including the extension past 17 m, and replayed 58,149 ASTRA intervals. The 11,629 saved clocks matched within 2.11 attoseconds. An unmodified relink repeated the first 188 steps with particle and reference snapshots and native statistics agreeing within \(1.8\times10^{-14}\) of their respective sampled scales.

The comparison uses 1,902 common emittance stations and 2,330 energy stations. It uses normalized canonical emittance through 4.27 m, with \(p^{\mathrm{can}}=p^{\mathrm{mech}}+qA\) and the common solenoid maps, and normalized mechanical emittance downstream. \(dE\) is the RMS kinetic-energy spread from the native statistics. All deviations are signed relative to ASTRA at common longitudinal positions. The dotted line on the emittance plot marks the 4.27 m change of convention. In the CSV, `ported_rk4` denotes the solve-first control. `ported_birth_first` denotes the upstream port.

The inputs, rerun commands, and native output locations are in the [experiment register, opalx-ex-1](../../../opalx-ex.md). The pushed source is on the [collective RK4 feature branch](https://github.com/OPALX-project/OPALX/tree/codex/collective-rk4-on-master). Related solver work is recorded in [OPALX PR #708](https://github.com/OPALX-project/OPALX/pull/708).

[Comparison plot (PDF)](2026-12-11-rk4-emission-order.pdf) · [Numerical data (CSV)](2026-12-11-rk4-emission-order.csv) · [Codex chat](2026-12-11-codex-chat.md)
