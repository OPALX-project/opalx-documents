#!/usr/bin/env python3
"""Validate endpoint closure, drift/frame identity, convergence and MPI reruns."""
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd

P = Path(__file__).resolve().parent
f = pd.read_csv(P / "endpoint_comparison_default.csv")
refined = pd.read_csv(P / "endpoint_comparison_refined.csv")
refs = json.loads((P / "reference_states_default.json").read_text())
rows = []
for r in refs:
    def mat(surface):
        z = f[(f.case == r["case"]) & (f.surface == surface)
              & (f.form == "raw") & (f.block == "vertical")]
        return z.python.to_numpy().reshape(2, 2)
    w = np.array(r["matched_endpoint"])
    u = w[3:] / np.linalg.norm(w[3:])
    cosine = float(u @ np.array([-.5, 0., math.sqrt(3)/2]))
    extra = r["extra_path"]
    # After the fixed design plane the reference is field free. y is unchanged
    # by the in-plane frame rotation; y' gains cos(angle). Then drift by extra.
    predicted = np.array([[1., extra], [0., 1.]]) @ np.diag([1., cosine]) @ mat("original")
    error = np.max(np.abs(predicted - mat("matched")))
    assert error < 2e-10, (r["case"], error)
    rows.append(dict(case=r["case"], extra_path_m=extra, cos_frame_angle=cosine,
                     prediction_max_error=error))
checks = pd.DataFrame(rows)
checks.to_csv(P / "drift_identity_check.csv", index=False)
print(checks.to_string(index=False))
for name, frame in [("default", f), ("refined", refined)]:
    subset = frame[(frame.surface == "matched") & (frame.entry == "R34")
                   & (frame.form == "nominal_drifts_removed")]
    assert len(subset) == 4
    # 0.1 nm is comfortably above observed numerical error and far below the
    # original 23 um--2.2 mm discrepancy. No production tolerance is changed.
    assert subset.residual.abs().max() < 1e-10
    print(name, "maximum matched R34 residual [m]:", subset.residual.abs().max())
keys = ["case", "surface", "block", "form", "entry"]
both = f.merge(refined, on=keys, suffixes=("_base", "_fine"))
subset = both[(both.entry == "R34") & (both.form == "nominal_drifts_removed")]
change = abs(subset.python_base - subset.python_fine).max()
assert change < 1e-10
print("R34 change on halving perturbation and max step [m]:", change)


def parse(path):
    lines = path.read_text().splitlines()
    k = next(i for i, s in enumerate(lines) if "Combined linear transfer map" in s)
    return np.array([[float(x) for x in re.sub(r"OPAL-X(?:\{\d+\})?>", "", lines[k+1+i]).split()]
                     for i in range(6)])


a = parse(P / "opalx-reruns/rank1/run-info2.out")
b = parse(P / "opalx-reruns/rank2/run-info2.out")
s = parse(P / "opalx-551-reproduction/opalx/A-fint0/A-fint0.out")
mpi_error = abs(a-b).max()
archive_error = abs(a-s).max()
assert mpi_error < 1e-12
message = ("Existing executable revision: 8467ce03c26a3d39e2b1f53f2f49d600b270c5b7\n"
           "Archived revision: c20fbbdce74d4b1c92f8ad32f1955a7950d47f17\n"
           f"Fresh rank1 versus rank2 max full-map difference: {mpi_error:.12g}\n"
           f"Fresh versus archived max full-map difference: {archive_error:.12g}\n")
(P / "opalx-reruns/comparison.txt").write_text(message)
print(message)
