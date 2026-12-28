#!/usr/bin/env python3
"""Independent checks for the read-only convention study."""
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

P = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("study", P / "analyze_convention.py")
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
t = a.t
data = json.loads((P / "integrals.json").read_text())
base = pd.read_csv(P / "geometry_sweep_default.csv")
fine = pd.read_csv(P / "geometry_sweep_refined.csv")
both = base.merge(fine, on=["g", "mode", "fint"], suffixes=("_base", "_fine"))
assert len(both) == 9
checks = {}
for entry in ["R33", "R34", "R43", "R44", "K_equivalent"]:
    change = abs(both[entry+"_base"]-both[entry+"_fine"]).max()
    # Integration refinement check; mixed output units are explicitly reported.
    assert change < 3e-8, (entry, change)
    checks["refinement_max_"+entry] = float(change)
# Check variational result against independently finite-differenced bundle code.
hm, vm, ref = t.blocks(.2, 0., "arc", eps=1e-5)
row = fine[(fine.g == .2) & (fine.fint == 0.) & (fine['mode'] == 'arc')].iloc[0]
error = abs(vm - np.array([[row.R33, row.R34], [row.R43, row.R44]])).max()
assert error < 1e-8
checks["variational_vs_original_finite_difference_max"] = float(error)
# Analytic curl in the smooth curved entrance chart at y=0:
# curl_x_local = (1 - 1/(1+h*x)) F_s. This is a leading-order error,
# not a higher-order truncation term.
x, arc = .01, .1
div, curl = a.derivative_matrix(a.point(x, 0., arc), .2, 0., "arc", 2.5e-6)
ex = np.array([math.cos(t.H*arc), 0., math.sin(t.H*arc)])
fs = -t.enge(-arc, .2)[1]
expected = (1.-1./(1.+t.H*x))*fs
assert abs(float(curl@ex)-expected) < 3e-9
checks["arc_curl_local_x_measured"] = float(curl@ex)
checks["arc_curl_local_x_analytic"] = expected
# For the planar patch, the Bx-only term violates curl_s at y=0.
r = a.point(0., 0., arc)
div, curl = a.derivative_matrix(r, .2, .1, "perp", 2.5e-6)
coef = math.tan(.5*t.H*.2*.1)
expected = -coef*(-t.enge(-r[2], .2)[1])
assert abs(curl[2]-expected) < 1e-10
checks["additive_term_curl_normal_measured"] = float(curl[2])
checks["additive_term_curl_normal_analytic"] = expected
# Away from boundaries: curved-chart curl_y is O(y); planar truncation curl_x O(y^2).
scaling = {}
for mode, component, power in [("arc", 1, 1), ("perp", 0, 2)]:
    values = []
    for y in [.001, .0005, .00025]:
        div, curl = a.derivative_matrix(a.point(0., y, arc), .2, 0., mode, 1e-6)
        values.append(abs(curl[component]))
    ratios = np.array(values[:-1])/np.array(values[1:])
    assert np.max(abs(ratios-2**power)) < .002
    scaling[mode] = dict(component=component, magnitudes=values, ratios=ratios.tolist())
checks["curl_scaling"] = scaling
# Approach to two DIFFERENT thin-fringe-equivalent limits.
for mode, limit in [("arc", data["arc_first_order_K"]), ("perp", data["K_Enge"])]:
    z = fine[(fine['mode'] == mode) & (fine.fint == 0.)].sort_values("g", ascending=False)
    errors = abs(z.K_equivalent.to_numpy()-limit)
    assert np.all(np.diff(errors) < 0.)
    assert errors[-1] < 6e-5
    checks[mode+"_limit_error_by_decreasing_gap"] = errors.tolist()
for g in [.2, .02, .002]:
    z = fine[(fine['mode'] == 'arc') & (fine.g == g)].set_index('fint')
    addition = z.loc[.1].K_equivalent-z.loc[0.].K_equivalent
    assert abs(addition-.05)<4e-5
    checks[f"half_gap_fint_0.1_addition_at_g_{g}"] = float(addition)
for row in data["illustrative_total_integral_profile_family"]:
    assert abs(row["achieved_integral"]-row["target"]) < 1e-10
    assert abs(row["efb_offset"]) < 1e-10
(P / "verification.json").write_text(json.dumps(checks, indent=2)+"\n")
print(json.dumps(checks, indent=2))
