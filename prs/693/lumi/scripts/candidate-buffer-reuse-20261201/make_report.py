"""Reproducible timing/physics report from verified compact LUMI evidence."""
from pathlib import Path
import json
import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/prab-candidate-selection-mpl")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

L = Path(__file__).resolve().parent
A = L / "evidence/analysis"


def group(name):
    if name in ("rotateBunchTo", "transformBunchTo"):
        return "Frame transforms (all callers)"
    if "Enge" in name:
        return "Enge derivatives"
    if "Boris::spatialCandidates" in name or "Boris::activeElements" in name:
        return "Field candidate scan / flags"
    if name.startswith(("ScalingFFAMagnet", "VariableRFCavity")):
        return "Other magnet / RF kernels"
    if any(key in name for key in ("FFT2D5", "Solve2d5", "Solver2d5")):
        return "2D5 solver (all named kernels)"
    if name.startswith("PROBE"):
        return "Particle-probe diagnostics"
    if "markOutsideAperture" in name:
        return "Aperture marking"
    if name == "Kokkos::Initialization Complete" or name.startswith("Kokkos::ViewFill"):
        return "Generic profiler labels / fills"
    return "Other kernels"


def main():
    s = json.loads((A / "summary.json").read_text())
    assert s["status"] == "PASS"
    timings = pd.read_csv(A / "native-timing-summary.csv")
    selected = timings[timings.timer.isin([
        "mainTimer", "External field eval", "2D5 Solve", "2D5 Geometry", "2D5 Poisson",
        "2D5 Warmup", "2D5 Plan", "TIntegration1", "TIntegration2"
    ])].pivot(index="timer", columns="which", values="median")
    selected["change_percent"] = 100 * (selected.candidate / selected.baseline - 1)
    selected.to_csv(L / "timing-comparison.csv")
    frames = []
    for which in ("baseline", "candidate"):
        f = pd.read_csv(A / f"steady-kernels-{which}.csv")
        f["group"] = f.Kernel_Name.map(group)
        g = f.groupby("group").agg(gpu_ns=("gpu_ns", "sum"), calls=("calls", "sum"))
        assert g.gpu_ns.sum() == f.gpu_ns.sum()
        g["gpu_s"] = g.gpu_ns * 1e-9
        g["gpu_share_percent"] = g.gpu_ns / g.gpu_ns.sum() * 100
        assert abs(g.gpu_share_percent.sum() - 100) < 1e-10
        g["which"] = which
        frames.append(g.reset_index())
    groups = pd.concat(frames, ignore_index=True)
    groups.to_csv(L / "gpu-group-comparison.csv", index=False)
    beam = pd.read_csv(A / "beam-validation.csv")
    matched = pd.read_csv(A / "matched-particles.csv")
    candidate = beam[beam.phase.str.contains("candidate")]
    clean = pd.read_csv(A / "clean-runs.csv")
    wall = clean.groupby("which").process_wall_s.median()
    main = selected.loc["mainTimer"]
    metrics = dict(
        process_wall_baseline_s=float(wall.baseline), process_wall_candidate_s=float(wall.candidate),
        process_wall_change_percent=float(100 * (wall.candidate / wall.baseline - 1)),
        main_baseline_s=float(main.baseline), main_candidate_s=float(main.candidate),
        main_change_percent=float(main.change_percent),
        max_candidate_RMS_delta_over_spread=float(candidate.max_RMS_delta_over_spread.max()),
        max_candidate_spread_relative_change=float(candidate.max_spread_relative_change.max()),
    )
    frame_rows = groups[groups.group.eq("Frame transforms (all callers)")].set_index("which")
    candidate_rows = groups[groups.group.eq("Field candidate scan / flags")].set_index("which")
    metrics.update(
        selection_gpu_baseline_s=float(candidate_rows.loc["baseline", "gpu_s"]),
        selection_gpu_candidate_s=float(candidate_rows.loc["candidate", "gpu_s"]),
        selection_gpu_change_percent=float(100 * (candidate_rows.loc["candidate", "gpu_s"] /
                                                  candidate_rows.loc["baseline", "gpu_s"] - 1)),
        frame_gpu_baseline_s=float(frame_rows.loc["baseline", "gpu_s"]),
        frame_gpu_candidate_s=float(frame_rows.loc["candidate", "gpu_s"]),
        frame_gpu_change_percent=float(100 * (frame_rows.loc["candidate", "gpu_s"] /
                                              frame_rows.loc["baseline", "gpu_s"] - 1)),
        gpu_kernel_change_percent=float(100 * (s["trace_windows"]["candidate"]["gpu_kernel_s"] /
                                               s["trace_windows"]["baseline"]["gpu_kernel_s"] - 1)),
    )
    (L / "report-metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "pdf.fonttype": 42, "ps.fonttype": 42})
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(13, 6.6), gridspec_kw={"width_ratios": [.7, 1.9]})
    colors = ["#7B8FAD", "#C47736"]
    native = timings[timings.timer.eq("mainTimer")].set_index("which")
    for y, which in enumerate(["baseline", "candidate"]):
        row = native.loc[which]
        ax.barh(y, row["median"], color=colors[y], height=.55,
                xerr=np.array([[row["median"] - row["min"]], [row["max"] - row["median"]]]),
                error_kw={"capsize": 4, "ecolor": "#222222"})
        ax.text(.2, y, f'{row["median"]:.3f} s', va="center", color="white", weight="bold")
    ax.set_yticks([0, 1], ["Baseline", "Buffer reuse"])
    ax.set_ylim(1.8, -.8)
    ax.set_xlabel("Native mainTimer (s), 512 steps")
    ax.set_title(f'Clean median: {metrics["main_change_percent"]:+.1f}%', loc="left", weight="bold")
    wide = groups.pivot(index="group", columns="which", values="gpu_s")
    wide = wide.sort_values("baseline", ascending=False)
    y = np.arange(len(wide))
    for offset, which, color in [(-.18, "baseline", colors[0]), (.18, "candidate", colors[1])]:
        bx.barh(y + offset, wide[which], height=.32, color=color, label=which.capitalize())
    bx.set_yticks(y, wide.index)
    bx.invert_yaxis()
    bx.set_xlabel("Summed GPU kernel duration (s), matched post-warmup windows")
    bx.set_title("Where device work changed", loc="left", weight="bold")
    bx.legend(frameon=False, loc="lower right")
    for axis in (ax, bx):
        axis.spines[["top", "right", "left"]].set_visible(False)
        axis.tick_params(axis="y", length=0)
        axis.set_axisbelow(True)
        axis.grid(axis="x", color="#E7E7E7", linewidth=.7)
    fig.suptitle("Candidate flag-buffer reuse: one GPU", x=.04, ha="left", weight="bold", fontsize=17)
    fig.text(.04, .915, "50 π mm mrad · 131,072 particles · identical inputs and allocated GPU · Release -O3 / gfx90a", fontsize=11)
    fig.text(.04, .03, "Left: two unprofiled trials per executable; whiskers show min–max, including startup.\n"
             "Right: tracing adds overhead; kernel durations are not an additive wall-time breakdown. Frame totals include all callers.", fontsize=9.5)
    fig.subplots_adjust(left=.085, right=.98, top=.84, bottom=.18, wspace=.98)
    for suffix in ("png", "pdf"):
        fig.savefig(L / f"candidate-comparison.{suffix}", dpi=200, facecolor="white")
    plt.close(fig)
    # Coordinate-wise paired error and width agreement; reference is clean baseline.
    f = matched[matched.phase.eq("clean-candidate-1")].set_index("coordinate")
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8))
    for axis, column, title in zip(axes,
            ["rms_delta_over_spread", "spread_relative_change"],
            ["Paired-particle RMS difference / beam rms", "Relative change in beam rms"]):
        values=f[column].abs()
        axis.bar(values.index, np.maximum(values, 1e-17), color="#426C9B")
        axis.set_yscale("log")
        axis.set_title(title, fontsize=11)
        axis.spines[["top", "right"]].set_visible(False)
        axis.set_axisbelow(True)
        axis.grid(axis="y", color="#E7E7E7")
    fig.suptitle("Short-profile beam agreement: all 131,072 particles retained", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, .94))
    for suffix in ("png", "pdf"):
        fig.savefig(L / f"beam-comparison.{suffix}", dpi=200, facecolor="white")
    source = s["request"]
    jobs = json.loads((L / "jobs.json").read_text())
    tests = json.loads((L / "local-test-results.json").read_text())["results"]
    hips = s["build"]["tests"]
    text = f'''# Candidate flag-buffer reuse experiment

Conclusion: correctness passes, but the measured native mainTimer reduction is only {abs(main.change_percent):.2f}% in two trials per executable with overlapping trial ranges. This does not demonstrate a meaningful runtime improvement. Both candidate-selection changes were reverted from the active source at the user’s request. The earlier frame and Enge improvements are preserved; staged trial patches and data remain available. No further OPALX tracking micro-optimisation is planned before the IPPL design work.

In this tested variant, the original particle-wise scan and exact support predicates were retained, and its device flag allocation and host mirror were reused, with every active flag cleared each call. No candidate membership survives across calls. Field kernels, arithmetic, element order and frame-aware accumulation are unchanged. The preceding team-per-element experiment was correct but did not improve scan time, so it is retained as a rejected experiment in ../prab-candidate-selection-20261201.

## Paired one-GPU result

Identical baseline/candidate 512-step inputs, 131072 particles, dt=20 ps, batch size 128; same GPU, ABBA clean timing order. Compilation job {jobs.get('initial_build_job', jobs['build_job'])}, successful test job {s['build']['job']}, profile job {s['job']}. Source fingerprint `{source['source_fingerprint']}`. Baseline binary `{source['binaries']['baseline']}`; candidate `{source['binaries']['candidate']}`.

| Measurement | Current baseline | Buffer reuse | Change |
|---|---:|---:|---:|
| Clean process time, median | {wall.baseline:.4f} s | {wall.candidate:.4f} s | {metrics['process_wall_change_percent']:+.2f}% |
| Native mainTimer, median | {main.baseline:.4f} s | {main.candidate:.4f} s | {main.change_percent:+.2f}% |

Two clean trials per executable characterize this short sample, not production uncertainty. Startup is included; native inclusive timers overlap. GPU-group comparisons use matched traces after 100 warmup steps; profiler overhead prevents interpreting their duration shares as wall-time percentages or percent of peak performance. This paired figure groups unchanged raw labels: `Kokkos::Initialization Complete` mixes FFT and memory operations, as traced in ../prab-post-frame-breakdown-20261201/README.md; it does not denote startup. No full-turn runtime or tune validation is claimed.

External-field native time changes from {selected.loc['External field eval', 'baseline']:.4f} to {selected.loc['External field eval', 'candidate']:.4f} s ({selected.loc['External field eval', 'change_percent']:+.2f}%). This inclusive native timer is subject to asynchronous attribution; use the trace to corroborate the mechanism. Unchanged phases are compared in gpu-group-comparison.csv. Whole-array frame kernels change from {metrics['frame_gpu_baseline_s']:.6f} to {metrics['frame_gpu_candidate_s']:.6f} s ({metrics['frame_gpu_change_percent']:+.2f}%). Post-warmup dispatch count changes from {s['trace_windows']['baseline']['dispatches']} to {s['trace_windows']['candidate']['dispatches']}; total GPU kernel duration changes {metrics['gpu_kernel_change_percent']:+.2f}%.

The target candidate scan / flag GPU kernels change from {metrics['selection_gpu_baseline_s']:.6f} to {metrics['selection_gpu_candidate_s']:.6f} s ({metrics['selection_gpu_change_percent']:+.2f}%) in the matched post-warmup windows. The scan label remains Boris::spatialCandidates; kernel symbols change from the tracker lambda to CandidateSelection::scan, so both are explicitly included in the counter capture.

Candidate scan counter resources, selected dispatch duration and traffic are retained in evidence/analysis/kernel-comparison.csv. Counter samples 5–10 can precede tracking warmup, and replay changes execution; use clean timings for speed and the matched trace for after-warmup kernel costs. No claim about percent of peak performance or register spilling follows from these counters.

## Beam checks

All phases retain all 131072 particle IDs and finite final six-dimensional coordinates at the expected time. Candidate maximum paired-particle RMS difference divided by baseline coordinate rms: **{metrics['max_candidate_RMS_delta_over_spread']:.4g}**. Maximum relative change of coordinate rms: **{metrics['max_candidate_spread_relative_change']:.4g}**. Predeclared short-capture guards are 1e-6 and 1e-7 respectively; these are separate from unchanged C++ test tolerances. The detailed six coordinates and statistics are in `evidence/analysis/matched-particles.csv` and `statistics-comparison.csv`.

{len(tests)} local and {len(hips)} HIP test launches passed, including 1/2/4 ranks. The new candidate test compares exact flags against the original per-hit atomic device oracle for mixed element descriptors, general transforms, support boundaries, empty ranks, full/partial tiles, changed coordinates, retained allocations and changing lattice sizes. Existing frame, fringe, RF, Boris, probe and 2D5 tests remain in the validation set. This short capture is insufficient to establish long-term tune/energy conservation.

## Decision context for IPPL integration

Pause broad tuning of OPALX tracking after this comparison. Candidate selection and external-field evaluation are adapter/tracker costs rather than the portable 2D5 solver core. Freeze a versioned numerical and performance baseline, keep the existing tests and NAFF/beam analysis as acceptance checks, and use a bounded hardware-characterisation pass to inform new geometry, projection, FFT batching, data-layout and halo interfaces. The identified 39.3% solver fraction is a GPU-kernel duration share, not a recoverable fraction of clean application wall time. See roofline-readiness.md and installed-counter-definitions.json for present measurement coverage and missing FP64/calibration data; no extra roofline jobs have been started.

OrbitThreader already computes reference states in memory, but currently retains the complete sample vector only for enabled transfer-map generation and moves it into the map builder. FFT2D5 still loads a file once on first initialisation, then retains the device path. The PRAB inputs explicitly supply reference-path.dat with32769points. The proposed IPPL boundary is an immutable in-memory path view/geometry, with orbit generation and optional file loading/export in the OPALX adapter. Sampling must be explicit: current path logs contain decimated step midpoints at8significantdigits, whereas transfer-map samples are endpoints; they must not be silently substituted. No path-handling implementation was changed by this experiment.

## Reproduce

```bash
cd /Users/adelmann/git/opalx
~/.venv-h6/bin/python output/prab-candidate-buffer-reuse-20261201/make_report.py
```

The active working tree has been restored to the pre-experiment frame-optimisation files. Restored-source test logs live in restored-baseline/ and restore-tests.log (23 launches,633 per-rank cases); restoration.json records exact hashes. To rebuild the rejected experiment, use task.patch or evidence/overlay in a separate checkout over the recorded frame baseline, rather than applying it to the active source.

`prepare_remote.py` verifies the immutable baseline and dependency/source/input hashes, stages only the task overlay, and submits build/tests plus a dependent short profile. It reuses an existing submission when `jobs.json` exists remotely. `watch_and_reduce.py` waits for this experiment, reduces on LUMI, and collects a SHA-verified compact archive. Large raw data remain at `{json.loads((L/'jobs.json').read_text())['root']}`. The evidence includes the exact build/profile commands and native `timing.dat` references; there is no timing wrapper in the particle executable.
'''
    (L / "README.md").write_text(text)
    print(json.dumps(metrics, indent=2))
    print(selected.to_string())
    print(groups.to_string(index=False))


if __name__ == "__main__":
    main()
