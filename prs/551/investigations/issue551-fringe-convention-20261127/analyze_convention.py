#!/usr/bin/env python3
"""Read-only investigation of issue 551 bundle fields and integral semantics.

No production changes. Import original field exactly. Vertical maps use an
independent variational integration, avoiding finite-difference amplitudes.
All geometry comparisons use common fixed nominal planes and nominal axes.
"""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import quad, solve_ivp

HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent / "issue551-r34-20261127/opalx-551-reproduction"
s = importlib.util.spec_from_file_location("tracker", BUNDLE / "analytic/track_field_model.py")
t = importlib.util.module_from_spec(s)
s.loader.exec_module(t)


def point(x, y, arc):
    phi = t.H * arc
    return np.array([(math.cos(phi)-1)/t.H + x*math.cos(phi), y,
                     math.sin(phi)/t.H + x*math.sin(phi)])


def derivative_matrix(r, g, fint, mode, step):
    span = abs(t.enge(-5*g, g)[0]-t.enge(5*g, g)[0])
    coef = math.tan(.5*t.H*g*fint)/span
    jac = np.zeros((3, 3))
    for j in range(3):
        delta = np.eye(3)[j]*step
        jac[:, j] = (t.field(r+delta, g, coef, mode)-t.field(r-delta, g, coef, mode))/(2*step)
    curl = np.array([jac[2, 1]-jac[1, 2], jac[0, 2]-jac[2, 0], jac[1, 0]-jac[0, 1]])
    return np.trace(jac), curl


def vertical(g, fint, mode, divisor):
    span = abs(t.enge(-5*g, g)[0]-t.enge(5*g, g)[0])
    coef = math.tan(.5*t.H*g*fint)/span
    end = t.EXIT + np.array([-t.SE, 0., t.CE])
    normal = np.array([-t.SE, 0., t.CE])

    def rhs(l, w):
        base = t.rhs(l, w[:6], g, coef, mode)
        # Bx and Bz are exactly linear in y in the supplied field model.
        probe = w[:3].copy()
        probe[1] = 1.
        b = t.field(probe, g, coef, mode)
        k = t.H*(w[5]*b[0]-w[3]*b[2])
        a = np.array([[0., 1.], [k, 0.]])
        return np.r_[base, (a @ w[6:].reshape(2, 2)).ravel()]

    def stop(l, w):
        return np.dot(w[:3]-end, normal)
    stop.terminal, stop.direction = True, 1
    sol = solve_ivp(rhs, (0., 4.), np.r_[0., 0., -1., 0., 0., 1., np.eye(2).ravel()],
                    method="DOP853", rtol=1e-12, atol=1e-14,
                    max_step=g/divisor, events=stop)
    assert sol.success and len(sol.t_events[0]) == 1
    w = sol.y_events[0][0]
    v = w[6:].reshape(2, 2)
    v[1, :] /= np.dot(w[3:6], normal)
    d = np.array([[1., -1.], [0., 1.]])
    v = d @ v @ d
    # Stable thin-edge-equivalent diagnostic; NOT the profile's defining integral.
    r43 = v[1, 0]
    k = r43 / (1. + math.sqrt(1. + t.LB*r43))
    keff = math.atan(k/t.H)/(t.H*g)
    return dict(g=g, fint=fint, mode=mode, R33=v[0,0], R34=v[0,1], R43=r43,
                R44=v[1,1], K_equivalent=keff, path_to_design_plane=sol.t_events[0][0],
                vertical_raw_determinant=np.linalg.det(v))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--divisor", type=float, default=10.)
    parser.add_argument("--tag", default="default")
    parser.add_argument("--small-gap", type=float, default=.002)
    args = parser.parse_args()
    for line in (BUNDLE / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        assert hashlib.sha256((BUNDLE/name.lstrip("*")).read_bytes()).hexdigest() == digest
    k0 = quad(lambda u: t.enge(u, 1.)[0]*(1.-t.enge(u, 1.)[0]), -5, 5,
              epsabs=1e-13, epsrel=1e-13)[0]
    inside = quad(lambda u: 1.-t.enge(u, 1.)[0], -5, 0., epsabs=1e-13)[0]
    outside = quad(lambda u: t.enge(u, 1.)[0], 0., 5, epsabs=1e-13)[0]
    data = dict(K_Enge=k0, I_inside=inside, I_outside=outside,
                efb_offset_in_gaps=outside-inside,
                arc_first_order_K=k0-inside,
                additive_fint_to_match_profile_at_small_gap=2*inside)
    # A shifted/stretched profile provides an explicit TOTAL-integral parameterization.
    targets = []
    for target in [.1, .369458482966, .5]:
        lam = target/k0
        delta = outside-inside
        profile = lambda u: t.enge(u/lam+delta, 1.)[0]
        k = quad(lambda u: profile(u)*(1-profile(u)), -5*lam, 5*lam,
                 epsabs=1e-13)[0]
        area = quad(lambda u: profile(u), 0, 5*lam, epsabs=1e-13)[0] - quad(
            lambda u: 1-profile(u), -5*lam, 0, epsabs=1e-13)[0]
        assert abs(k-target)<1e-10 and abs(area)<1e-10
        targets.append(dict(target=target, width_scale=lam, achieved_integral=k, efb_offset=area))
    data["illustrative_total_integral_profile_family"] = targets
    (HERE / "integrals.json").write_text(json.dumps(data, indent=2)+"\n")
    print(json.dumps(data, indent=2), flush=True)

    # In a smooth entrance patch, numerically test derivatives in GLOBAL Cartesian axes.
    rows = []
    for mode, fint, x, y in [("arc", 0., .01, 0.), ("arc", 0., 0., .001),
                             ("perp", 0., .01, 0.), ("perp", 0., 0., .001),
                             ("perp", .1, 0., 0.), ("arc", .1, 0., 0.),
                             ("arc", 0., 0., .0005), ("arc", 0., 0., .00025),
                             ("perp", 0., 0., .0005), ("perp", 0., 0., .00025)]:
        r = point(x, y, .1)
        for step in [1e-5, 5e-6, 2.5e-6]:
            div, curl = derivative_matrix(r, .2, fint, mode, step)
            rows.append(dict(mode=mode, fint=fint, x=x, y=y, arc=.1, step=step,
                             div=div, curl_x=curl[0], curl_y=curl[1], curl_z=curl[2],
                             curl_norm=np.linalg.norm(curl)))
    frame = pd.DataFrame(rows)
    frame.to_csv(HERE / "maxwell_residuals.csv", index=False)
    print(frame.to_string(index=False), flush=True)
    # Compare source-profile geometries over decreasing g/rho, all on identical sections.
    maps = []
    for g in [.2, .02, args.small_gap]:
        for mode, fint in [("arc", 0.), ("perp", 0.), ("arc", .1)]:
            row = vertical(g, fint, mode, args.divisor)
            maps.append(row)
            print(row, flush=True)
    pd.DataFrame(maps).to_csv(HERE / f"geometry_sweep_{args.tag}.csv", index=False)


if __name__ == "__main__":
    main()
