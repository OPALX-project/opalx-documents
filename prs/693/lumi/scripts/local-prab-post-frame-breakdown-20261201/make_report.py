"""Regroup an existing GPU trace; no simulation or network access required."""
from pathlib import Path
import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/prab-post-frame-mpl")
import hashlib
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "prab-frame-transform-20261130/evidence/analysis"


def category(name):
    if name.startswith("Unattributed GPU"):
        return "Unattributed GPU copy / memset kernels"
    if name in ("rotateBunchTo", "transformBunchTo"):
        return "Frame transforms (all callers)"
    if "Enge" in name:
        return "Enge fringe derivatives"
    if "Boris::spatialCandidates" in name or "Boris::activeElements" in name:
        return "External-field candidate scan / flags"
    if name.startswith(("ScalingFFAMagnet", "VariableRFCavity")):
        return "Other magnet and RF field kernels"
    if any(key in name for key in ("FFT2D5", "Solve2d5", "Solver2d5")):
        return "2D5 solver (including attributed FFT / clear)"
    if name.startswith("PROBE"):
        return "Particle-probe diagnostics"
    if "markOutsideAperture" in name:
        return "Aperture marking"
    if name.startswith("opalx::moments"):
        return "Particle moments"
    if name.startswith("Kokkos::ViewFill"):
        return "Generic view fill (caller unresolved)"
    if name == "Kokkos::Initialization Complete":
        return "Unattributed memory / module kernels"
    return "Other kernels"


def main():
    kernels = pd.read_csv(SOURCE / "steady-kernels-candidate.csv")
    original_ns = int(kernels.gpu_ns.sum())
    original_calls = int(kernels.calls.sum())
    # Resolve generic labels using HIP correlations and launch neighbours in
    # the same existing capture. Leave copy/memset subsystem ownership open.
    api = json.loads((ROOT / "generic-label-classification.json").read_text())
    context = json.loads((ROOT / "kernel-context.json").read_text())
    modules = [x for key, x in context.items() if key in api["hipModuleLaunchKernel"]["ids"]]
    assert all(set(x["next"]) <= {"FFT2D5Batch::columns", "FFT2D5Batch::rows",
                                    "FFT2D5Batch::applyGreen", "FFT2D5Batch::field"}
               for x in modules)
    fills = kernels.loc[kernels.Kernel_Name.eq("Kokkos::ViewFill-1D")].iloc[0]
    assert context["194"]["prev"] == {"Solve2d5::solvePoissons::occupancy": 411}
    assert context["194"]["next"] == {"FFT2D5Batch::green": 411}
    assert context["194"]["gpu_ns"] + context["24"]["gpu_ns"] == int(fills.gpu_ns)
    generic = kernels.loc[kernels.Kernel_Name.eq("Kokkos::Initialization Complete")].iloc[0]
    assert sum(x["gpu_ns"] for x in api.values()) == int(generic.gpu_ns)
    assert sum(x["gpu_ns"] for x in modules) == api["hipModuleLaunchKernel"]["gpu_ns"]
    extra = []
    for name, calls, ns, why in [
        ("FFT2D5 backend module kernels (attributed)", sum(x["calls"] for x in modules),
         sum(x["gpu_ns"] for x in modules), "HIP launch correlation, FFT neighbours and transformBatch source"),
        ("FFT2D5 electric-grid clear (attributed)", context["194"]["calls"],
         context["194"]["gpu_ns"], "All 411 launches between occupancy and batch green; solveBatched reset"),
        ("Unattributed GPU copy kernels", api["hipMemcpy"]["calls"] + api["hipMemcpyAsync"]["calls"],
         api["hipMemcpy"]["gpu_ns"] + api["hipMemcpyAsync"]["gpu_ns"], "HIP API correlation; subsystem not assigned"),
        ("Unattributed GPU memset kernels", api["hipMemsetAsync"]["calls"],
         api["hipMemsetAsync"]["gpu_ns"], "HIP API correlation; mixed caller contexts"),
        ("Scalar charge / mass view updates", context["24"]["calls"],
         context["24"]["gpu_ns"], "Two single-scalar fills per step; emission mass/charge refresh source"),
    ]:
        extra.append(dict(Kernel_Name=name, calls=calls, gpu_ns=ns, mean_ns=ns/calls,
                          private_bytes=None, gpu_share_percent=100*ns/original_ns, attribution=why))
    kernels = kernels.loc[~kernels.Kernel_Name.isin([
        "Kokkos::Initialization Complete", "Kokkos::ViewFill-1D"])].copy()
    kernels["attribution"] = "Original explicit kernel label"
    kernels = pd.concat([kernels, pd.DataFrame(extra)], ignore_index=True)
    assert kernels.gpu_ns.sum() == original_ns
    assert kernels.calls.sum() == original_calls
    kernels["category"] = kernels.Kernel_Name.map(category)
    groups = kernels.groupby("category", as_index=False).agg(
        gpu_ns=("gpu_ns", "sum"), calls=("calls", "sum")
    )
    groups["gpu_s"] = groups.gpu_ns * 1e-9
    groups["gpu_share_percent"] = groups.gpu_ns / kernels.gpu_ns.sum() * 100
    groups = groups.sort_values("gpu_ns", ascending=False).reset_index(drop=True)
    assert groups.gpu_ns.sum() == kernels.gpu_ns.sum()
    assert abs(groups.gpu_share_percent.sum() - 100) < 1e-10
    assert abs(kernels.gpu_share_percent.sum() - 100) < 1e-8
    kernels.to_csv(ROOT / "annotated-kernels.csv", index=False)
    groups.to_csv(ROOT / "gpu-kernel-breakdown.csv", index=False)
    native = pd.read_csv(SOURCE / "native-timing-summary.csv")
    native[native.which == "candidate"].to_csv(ROOT / "current-native-timers.csv", index=False)
    metadata = json.loads((SOURCE / "summary.json").read_text())
    provenance = {
        "profile_job": metadata["job"],
        "binary_sha256": metadata["request"]["binaries"]["candidate"],
        "source_fingerprint": metadata["request"]["source_fingerprint"],
        "steps": metadata["request"]["steps"],
        "warmup_steps_excluded": metadata["trace_warmup_steps"],
        "traced_window_s": metadata["trace_windows"]["candidate"]["window_s"],
        "summed_gpu_kernel_duration_s": float(groups.gpu_s.sum()),
        "source_sha256": {
            name: hashlib.sha256((SOURCE / name).read_bytes()).hexdigest()
            for name in ("steady-kernels-candidate.csv", "native-timing-summary.csv", "summary.json")
        },
        "attribution_sha256": {
            name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in ("generic-label-classification.json", "kernel-context.json",
                         "classify_labels_remote.py", "kernel_context_remote.py")
        },
    }
    (ROOT / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "pdf.fonttype": 42, "ps.fonttype": 42})
    colors = []
    for name in groups.category:
        if name.startswith("2D5"):
            colors.append("#426C9B")
        elif name.startswith(("Frame", "Enge", "External-field", "Other magnet")):
            colors.append("#C47736")
        elif "unresolved" in name or name.startswith("Unattributed"):
            colors.append("#9A9A9A")
        else:
            colors.append("#678B7B")
    fig, ax = plt.subplots(figsize=(10.5, 6.8))
    ax.barh(groups.category, groups.gpu_share_percent, color=colors, height=.68)
    ax.invert_yaxis()
    for y, share in enumerate(groups.gpu_share_percent):
        ax.text(share + .25, y, f"{share:.1f}%", va="center", fontsize=11)
    ax.set_xlim(0, 45)
    ax.set_xlabel("Share of summed GPU kernel duration after 100 warmup steps (%)")
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#E5E5E5", linewidth=.7)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.suptitle("One GPU after warmup: remaining work", x=.04, ha="left",
                 fontsize=17, weight="bold")
    fig.text(.04, .915, "50 π mm mrad · 131,072 particles · frame-aware build · LUMI job 24170448",
             fontsize=11)
    fig.text(.04, .035,
             "Kernel shares are not wall-time shares or percent of peak performance.\n"
             "Projection (9.0%) is included within 2D5; copy/memset caller ownership remains unresolved.",
             fontsize=9.5, color="#444444")
    fig.subplots_adjust(left=.46, right=.96, top=.86, bottom=.15)
    for extension in ("png", "pdf"):
        fig.savefig(ROOT / f"one-gpu-breakdown.{extension}", dpi=200, facecolor="white")
    print(groups[["category", "gpu_s", "gpu_share_percent"]].to_string(index=False))
    print(f"Total GPU kernel duration: {groups.gpu_s.sum():.6f} s")


if __name__ == "__main__":
    main()
