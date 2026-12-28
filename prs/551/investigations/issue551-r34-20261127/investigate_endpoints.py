#!/usr/bin/env python3
"""Compare saved OPALX maps with unchanged bundle fields on matched surfaces.

Run with ~/.venv-h6/bin/python. Original archive files are never overwritten.
Path is the independent variable; only the reference stops at nominal path.
Perturbed rays always stop on the selected common plane.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
BUNDLE = HERE / "opalx-551-reproduction"
spec = importlib.util.spec_from_file_location("bundle_tracker", BUNDLE / "analytic/track_field_model.py")
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
NOMINAL = 2 * t.LD + t.LB
DESIGN_S = np.array([-t.SE, 0., t.CE])
DESIGN_X = np.array([t.CE, 0., t.SE])
DESIGN_END = t.EXIT + t.LD * DESIGN_S
DINV = np.array([[1., -t.LD], [0., 1.]])


def saved_map(case):
    lines = (BUNDLE / f"opalx/{case}/{case}.out").read_text().splitlines()
    k = next(i for i, line in enumerate(lines) if "Combined linear transfer map" in line)
    return np.array([[float(x) for x in lines[k + 1 + r].replace("OPAL-X>", "").split()]
                     for r in range(6)])[:4, :4]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--eps", type=float, default=1e-5)
    p.add_argument("--step-divisor", type=float, default=20.)
    p.add_argument("--tag", default="default")
    p.add_argument("--matched-only", action="store_true")
    args = p.parse_args()
    # Verify bundled originals before importing/running comparison scripts.
    for line in (BUNDLE / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        assert hashlib.sha256((BUNDLE / name.lstrip("*")).read_bytes()).hexdigest() == digest, name
    rows, refs = [], []
    for case, g, fint in [("A-fint0", .2, 0.), ("A-fint0p1", .2, .1),
                          ("B-fint0", .02, 0.), ("B-fint0p5", .02, .5)]:
        span = abs(t.enge(-5*g, g)[0] - t.enge(5*g, g)[0])
        coef = np.tan(.5*t.H*g*fint) / span

        def integrate(q, point=None, normal=None):
            u = np.array([q[1], q[3], 1.])
            u /= np.linalg.norm(u)
            w0 = np.r_[q[0], q[2], -t.LD, u]
            events = None
            if point is not None:
                def stop(s, w):
                    return np.dot(w[:3] - point, normal)
                stop.terminal, stop.direction = True, 1
                events = stop
            sol = solve_ivp(lambda s, w: t.rhs(s, w, g, coef, "arc"),
                            (0., NOMINAL if point is None else NOMINAL + .1), w0,
                            method="DOP853", rtol=1e-13, atol=1e-15,
                            max_step=g/args.step_divisor, events=events)
            assert sol.success, sol.message
            if point is None:
                return sol.y[:, -1], sol.t[-1]
            assert len(sol.t_events[0]) == 1
            return sol.y_events[0][0], sol.t_events[0][0]

        at_design, design_path = integrate(np.zeros(4), DESIGN_END, DESIGN_S)
        at_path, _ = integrate(np.zeros(4))
        ref_s = at_path[3:] / np.linalg.norm(at_path[3:])
        ref_x = np.cross([0., 1., 0.], ref_s)
        refs.append(dict(case=case, nominal_path=NOMINAL, path_to_design_plane=design_path,
                         extra_path=NOMINAL-design_path,
                         ref_design_x=float(np.dot(at_design[:3]-DESIGN_END, DESIGN_X)),
                         ref_design_xprime=float(np.dot(at_design[3:], DESIGN_X)/np.dot(at_design[3:], DESIGN_S)),
                         matched_endpoint=at_path.tolist()))
        opal = saved_map(case)
        for label, point, normal, xaxis in [
                ("original", DESIGN_END, DESIGN_S, DESIGN_X),
                ("frame_only", at_design[:3], ref_s, ref_x),
                ("endpoint_only", at_path[:3], DESIGN_S, DESIGN_X),
                ("matched", at_path[:3], ref_s, ref_x)]:
            if args.matched_only and label != "matched":
                continue
            m = np.zeros((4, 4))
            for j in range(4):
                q = np.zeros(4)
                q[j] = args.eps
                out = []
                for sign in [1., -1.]:
                    w, _ = integrate(sign*q, point, normal)
                    r, u = w[:3]-point, w[3:]
                    out.append(np.array([np.dot(r, xaxis), np.dot(u, xaxis)/np.dot(u, normal),
                                         r[1], u[1]/np.dot(u, normal)]))
                m[:, j] = (out[0]-out[1]) / (2*args.eps)
            for block, sl in [("horizontal", slice(0, 2)), ("vertical", slice(2, 4))]:
                for form in ["raw", "nominal_drifts_removed"]:
                    a, b = m[sl, sl], opal[sl, sl]
                    if form != "raw":
                        a, b = DINV @ a @ DINV, DINV @ b @ DINV
                    for i in range(2):
                        for j in range(2):
                            rows.append(dict(case=case, surface=label, block=block, form=form,
                                             entry=f"R{sl.start+i+1}{sl.start+j+1}",
                                             python=a[i,j], opalx=b[i,j], residual=a[i,j]-b[i,j]))
        print(case, "extra_path_m=", NOMINAL-design_path, flush=True)
    frame = pd.DataFrame(rows)
    frame.to_csv(HERE / f"endpoint_comparison_{args.tag}.csv", index=False)
    (HERE / f"reference_states_{args.tag}.json").write_text(json.dumps(refs, indent=2)+"\n")
    print(frame[(frame.entry == "R34") & (frame.form == "nominal_drifts_removed")].to_string(index=False))
    print("Matched maxima by case and block:")
    print(frame[(frame.surface == "matched") & (frame.form == "nominal_drifts_removed")]
          .groupby(["case", "block"]).residual.agg(lambda x: x.abs().max()).to_string())


if __name__ == "__main__":
    main()
