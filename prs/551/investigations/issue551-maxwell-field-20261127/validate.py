#!/usr/bin/env python3
"""Reproducible validation of the standalone Maxwell field candidate."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re

import numpy as np
import pandas as pd
from scipy.integrate import quad

from field_model import Bend, C, EY, encode, integrate, map6, profile

HERE = Path(__file__).resolve().parent
BUNDLE = HERE.parent / "issue551-r34-20261127/opalx-551-reproduction"
spec = importlib.util.spec_from_file_location("bundle", BUNDLE / "analytic/track_field_model.py")
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
J6 = np.kron(np.eye(3), [[0., 1.], [-1., 0.]])


def verify(condition, message):
    if not condition:
        raise AssertionError(message)


def serializable(v):
    if isinstance(v, np.ndarray):
        return v.tolist()
    if isinstance(v, dict):
        return {str(k): serializable(x) for k, x in v.items()}
    if isinstance(v, (np.integer, np.floating)):
        return v.item()
    if isinstance(v, list):
        return [serializable(x) for x in v]
    return v


def save(name, obj):
    (HERE/name).write_text(json.dumps(serializable(obj), indent=2)+"\n")


def archived_map(case):
    lines = (BUNDLE/f"opalx/{case}/{case}.out").read_text().splitlines()
    k = next(i for i, line in enumerate(lines) if "Combined linear transfer map" in line)
    return np.array([[float(x) for x in re.sub(r"OPAL-X(?:\{\d+\})?>", "", lines[k+1+i]).split()]
                     for i in range(6)])


def poles(ybound=.55):
    # Any zero of Re P(x+i y) in |y|<=Y lies within this Cauchy real-root bound.
    cb = [sum(abs(C[i])*math.comb(i, j)*ybound**(i-j)
              for i in range(j, 6) if (i-j) % 2 == 0) for j in range(6)]
    xbound = 1.+max(cb[:5])/abs(C[5])
    # Then this bounds |Im P|, so only finitely many odd pi branches are possible.
    ib = sum(abs(C[i])*sum(math.comb(i, j)*xbound**(i-j)*ybound**j
                          for j in range(1, i+1, 2)) for i in range(1, 6))
    kmin, kmax = math.ceil((-ib/math.pi-1)/2), math.floor((ib/math.pi-1)/2)
    roots = []
    for k in range(kmin, kmax+1):
        p = np.array(C, dtype=complex)
        p[0] -= 1j*(2*k+1)*math.pi
        for z in np.roots(p[::-1]):
            if abs(z.imag) <= ybound:
                roots.append(dict(re=float(z.real), im=float(z.imag), k=k,
                                  polynomial_residual=float(abs(np.polyval(p[::-1], z)))))
    verify(len(roots) > 0, "Pole search found no roots")
    closest = min(roots, key=lambda z: abs(z['im']))
    verify(abs(closest['im']) > .5, "Default profile has pole inside physical half gap")
    return dict(y_bound=ybound, cauchy_x_bound=xbound, imaginary_polynomial_bound=ib,
                k_range=[kmin, kmax], roots_in_strip=roots, closest=closest,
                default_half_gap_over_g=.5,
                width_scale_for_total_fint_0p1=.1/.3694584829661687,
                target_0p1_closest_pole_y_over_physical_g=abs(closest['im'])*.1/.3694584829661687)


def field_checks():
    bend = Bend()
    rows = []
    for face in range(2):
        n, o = bend.normals[face], bend.origins[face]
        for d in [-5., -1., -.689292646619, -.5, 0., .5, 1., 5.]:
            for y in [0., .05, .25, .4, .49]:
                r = o+d*bend.g*n+y*bend.g*EY
                b, j = bend.field(r, jacobian=True)
                scale = max(1., np.max(abs(j)))
                curl = np.max(abs(j-j.T))/scale
                div = abs(np.trace(j))/scale
                verify(curl < 2e-14 and div < 2e-14, "Analytic Maxwell identity")
                rows.append(dict(face=face, d_over_g=d, y_over_g=y, field_norm=np.linalg.norm(b),
                                 normalized_curl=curl, normalized_div=div))
    # Fourth-order Cartesian derivative convergence, independent of analytic Jacobian.
    fd = []
    points = [np.array([.01, y*bend.g, .1]) for y in [0., .1, .25, .4]]
    points += [bend.exit+.1*bend.normal+.05*EY,
               np.array([(math.cos(bend.theta/2)-1)/bend.h, .05,
                         math.sin(bend.theta/2)/bend.h])]
    for i, r in enumerate(points):
        b, expected = bend.field(r, True)
        scale = max(1., np.max(abs(expected)))
        for rel in [1e-3, 5e-4, 2.5e-4]:
            h = bend.g*rel
            columns = []
            for j in range(3):
                e = np.eye(3)[j]*h
                columns.append((bend.field(r-2*e)-8*bend.field(r-e)
                                +8*bend.field(r+e)-bend.field(r+2*e))/(12*h))
            actual = np.array(columns).T
            err = np.max(abs(actual-expected))/scale
            fd.append(dict(point=i, relative_step=rel, normalized_jacobian_error=err,
                           normalized_curl=np.max(abs(actual-actual.T))/scale,
                           normalized_div=abs(np.trace(actual))/scale))
            if rel == 2.5e-4:
                verify(err < 1e-8, "Cartesian finite-difference Jacobian")
    pot = []
    for r in points[:3]+points[4:]:
        h = bend.g*1e-5
        grad = np.array([(bend.potential(r+np.eye(3)[j]*h)-bend.potential(r-np.eye(3)[j]*h))/(2*h)
                         for j in range(3)])
        error = np.max(abs(grad-bend.field(r)))
        verify(error < 3e-8, "Potential gradient")
        pot.append(float(error))
    pd.DataFrame(rows).to_csv(HERE/"field_grid.csv", index=False)
    pd.DataFrame(fd).to_csv(HERE/"cartesian_derivatives.csv", index=False)
    return dict(grid_points=len(rows), max_normalized_analytic_curl=max(r['normalized_curl'] for r in rows),
                max_normalized_analytic_div=max(r['normalized_div'] for r in rows),
                potential_gradient_errors=pot)


def taylor_checks():
    bend = Bend()
    rows = []
    for order in [0, 1, 2, 3, 4]:
        for fraction in [.16, .08, .04]:
            r = np.array([0., fraction*bend.g, .1])
            error = np.max(abs(bend.field(r, taylor=order)-bend.field(r)))
            rows.append(dict(order=order, y_over_g=fraction, field_max_error=error))
    df = pd.DataFrame(rows)
    for order in [0, 1, 2, 3]:
        z = df[df.order == order].field_max_error.to_numpy()
        verify(np.all(np.diff(z) < 0.), "Taylor error decreases with y")
    at = df[df.y_over_g == .08].field_max_error.to_numpy()
    verify(np.all(np.diff(at) < 0.), "Taylor convergence in order")
    df.to_csv(HERE/"taylor_convergence.csv", index=False)
    return rows


def map_checks():
    records, maps = [], {}
    hard = archived_map("hardedge")
    d = np.eye(6)
    d[0, 1] = d[2, 3] = -1.
    for g in [.2, .02, .002]:
        bend = Bend(g=g)
        base = map6(bend, divisor=5.)
        fine = map6(bend, divisor=10.)
        convergence = np.max(abs(base['slopes']-fine['slopes']))
        symp = np.max(abs(fine['canonical'].T@J6@fine['canonical']-J6))
        verify(convergence < 3e-9, "Map integration convergence")
        verify(symp < 2e-9, "Canonical symplecticity")
        m = d @ fine['slopes'] @ d
        r43 = m[3,2]
        k = r43/(1.+math.sqrt(1.+bend.length*r43))
        keff = math.atan(k/bend.h)/(bend.h*g)
        records.append(dict(g=g, R21=m[1,0], R33=m[2,2], R34=m[2,3], R43=r43,
                            R44=m[3,3], K_equivalent=keff, path=fine['path'],
                            map_step_difference=convergence, canonical_symplectic_residual=symp,
                            raw_hardedge_map_max_difference=np.max(abs(fine['slopes']-hard))))
        maps[str(g)] = fine
        print("map", records[-1], flush=True)
    verify(np.all(np.diff([r['raw_hardedge_map_max_difference'] for r in records]) < 0.),
           "Approach to archived hard-edge full map")
    # Exact model and supplied perp field have the same near-axis coefficients
    # in these separated-fringe examples, despite different nonlinear completions.
    bundle_comparison = []
    for g in [.2, .02]:
        hm, vm, ref = t.blocks(g, 0., "perp", eps=1e-5)
        m = d @ maps[str(g)]['slopes'] @ d
        he, ve = np.max(abs(hm-m[:2,:2])), np.max(abs(vm-m[2:4,2:4]))
        verify(he < 3e-7 and ve < 3e-8, "Near-axis bundle perp map")
        bundle_comparison.append(dict(g=g, horizontal_max_difference=he, vertical_max_difference=ve))
    # Full 6x6 independent finite-difference check, including arrival time and momentum.
    fine = maps['0.2']
    finite = []
    for eps in [1e-5, 5e-6]:
        columns = []
        for j in range(6):
            q = np.zeros(6)
            q[j] = eps
            plus, _ = integrate(Bend(), q, divisor=10.)
            minus, _ = integrate(Bend(), -q, divisor=10.)
            columns.append((encode(plus, fine['xaxis'], fine['normal'])
                            -encode(minus, fine['xaxis'], fine['normal']))/(2*eps))
        mfd = np.array(columns).T
        error = np.max(abs(mfd-fine['slopes']))
        verify(error < 2e-7, "Independent full-map finite differences")
        finite.append(dict(eps=eps, max_map_difference=error, map=mfd))
    neg = map6(Bend(h=-.5, theta=-math.pi/6), divisor=10.)
    reflection = np.diag([-1., -1., 1., 1., 1., 1.])
    mirror_error = np.max(abs(neg['slopes']-reflection @ fine['slopes'] @ reflection))
    verify(mirror_error < 2e-10, "Bend-sign mirror symmetry")
    matched = map6(Bend(), divisor=10., matched_path=True)
    matched_symp = np.max(abs(matched['canonical'].T@J6@matched['canonical']-J6))
    verify(matched_symp < 2e-9, "Matched-path section symplecticity")
    pd.DataFrame(records).to_csv(HERE/"maps_summary.csv", index=False)
    save("full_maps.json", maps)
    save("matched_path_map.json", matched)
    save("finite_difference_maps.json", finite)
    return dict(bundle_perp_comparison=bundle_comparison,
                finite_difference_errors=[r['max_map_difference'] for r in finite],
                bend_sign_mirror_error=mirror_error, matched_path_symplectic_residual=matched_symp,
                matched_path=matched['path'])


def nonlinear_checks():
    bend = Bend()
    rows = []
    class BundlePerp(Bend):
        def field(self, r, **kw):
            return t.field(r, self.g, 0., "perp")
    for fraction in [.01, .1, .25, .4]:
        q = np.zeros(6)
        q[2] = fraction*bend.g
        exact, exact_path = integrate(bend, q, divisor=10.)
        for name, order in [("potential_N0", 0), ("potential_N1", 1),
                            ("potential_N2", 2), ("potential_N3", 3),
                            ("potential_N4", 4), ("bundle_perp", None)]:
            trial, path = integrate(BundlePerp() if name == 'bundle_perp' else bend,
                                    q, divisor=10., taylor=order)
            error = np.max(abs(trial[:6]-exact[:6]))
            rows.append(dict(initial_y_over_g=fraction, approximation=name,
                             state_max_error=error, path_error=path-exact_path,
                             y_error=trial[1]-exact[1], uy_error=trial[4]-exact[4]))
        print("nonlinear", fraction, "done", flush=True)
    df = pd.DataFrame(rows)
    for fraction in [.01, .1, .25]:
        z = df[(df.initial_y_over_g == fraction) & df.approximation.str.startswith('potential_')]
        errs = z.state_max_error.to_numpy()
        verify(errs[3] < errs[0], "Nonlinear Taylor convergence")
    df.to_csv(HERE/"nonlinear_comparison.csv", index=False)
    return dict(max_initial_y_over_g=.4,
                n4_errors=df[df.approximation=='potential_N4'].state_max_error.tolist())


def overlap_checks():
    rows = []
    for g in [.2, .6, 3.]:
        bend = Bend(g=g)
        phi = bend.theta/2
        mid = np.array([(math.cos(phi)-1)/bend.h, 0., math.sin(phi)/bend.h])
        value, jac = bend.field(mid, True)
        rows.append(dict(g=g, midplane_By=value[1], div=np.trace(jac),
                         curl=np.max(abs(jac-jac.T)), positive_midplane_field=bool(value[1]>0)))
    verify(rows[-1]['midplane_By'] < 0, "Strong overlap exclusion example")
    return rows


def main():
    for line in (BUNDLE/'SHA256SUMS').read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        verify(hashlib.sha256((BUNDLE/name.lstrip('*')).read_bytes()).hexdigest()==digest,
               "Bundle checksum: "+name)
    results = dict(profile_poles=poles(), field=field_checks(),
                   taylor_field=taylor_checks(), overlap=overlap_checks())
    save('checks_partial.json', results)
    print("field checks passed", flush=True)
    results['maps'] = map_checks()
    save('checks_partial.json', results)
    results['nonlinear'] = nonlinear_checks()
    k = quad(lambda u: profile(u, 1.)[0].real*(1.-profile(u, 1.)[0].real), -5., 5.,
             epsabs=1e-13)[0]
    verify(abs(k-.3694584829661687) < 2e-12, "Total integral")
    results['K_profile'] = k
    results['all_checks_passed'] = True
    save('validation.json', results)
    print(json.dumps(serializable(results), indent=2), flush=True)


if __name__ == '__main__':
    main()
