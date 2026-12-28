#!/usr/bin/env python3
"""Aperture, overlap and finite-support study for the fixed issue551 profile."""
import argparse
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar

from support_model import (
    Bend, COARSE, DEFAULT, P, REFERENCE, SupportedBend, admission, analytic,
    face, integrate, map6, potentials, tail_bound, transition,
)

HERE = Path(__file__).resolve().parent
J6 = np.kron(np.eye(3), [[0., 1.], [-1., 0.]])


def scalar(value):
    if isinstance(value, dict):
        return {str(k): scalar(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [scalar(v) for v in value]
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.bool_, np.floating, np.integer)):
        return value.item()
    return value


def save(name, value):
    (HERE/name).write_text(json.dumps(scalar(value), indent=2)+'\n')


def maxima(function):
    grid = np.linspace(-5., 5., 20001)
    values = function(grid)
    candidates = np.flatnonzero((values[1:-1] >= values[:-2]) &
                               (values[1:-1] >= values[2:]))+1
    # Include global grid maximum and refine the largest local peaks.
    candidates = sorted(set([int(np.argmax(values)),
                             *sorted(candidates, key=lambda i: values[i], reverse=True)[:12]]))
    best = (float(np.max(values)), float(grid[np.argmax(values)]))
    for i in candidates:
        lo, hi = grid[max(i-1, 0)], grid[min(i+1, len(grid)-1)]
        fit = minimize_scalar(lambda u: -float(function(u)), bounds=(lo, hi),
                              method='bounded', options={'xatol': 1e-13})
        if -fit.fun > best[0]:
            best = (-float(fit.fun), float(fit.x))
    return best


def aperture_study():
    previous = json.loads((REFERENCE/'validation.json').read_text())
    pole = abs(previous['profile_poles']['closest']['im'])
    rows = []
    for aperture in [0., .1, .25, .4, .425, .45, .475, .49, .5, .515]:
        fm, uf = maxima(lambda u: np.abs(analytic(u+1j*aperture)[0]))
        qm, uq = maxima(lambda u: np.abs(analytic(u+1j*aperture)[1]))
        z = complex(uf, aperture)
        f = complex(analytic(z)[0])
        gamma = 50.*np.finfo(float).eps/(1.-50.*np.finfo(float).eps)
        exponent_error = gamma*sum(abs(c)*abs(z)**j for j, c in enumerate(P.coef))
        estimate = abs(f*(1.-f))*exponent_error
        rows.append(dict(vertical_fraction=aperture, pole_margin=pole-aperture,
                         fractional_pole_margin=(pole-aperture)/pole,
                         peak_single_face_field=fm, peak_field_u=uf,
                         peak_g_derivative=qm, peak_derivative_u=uq,
                         illustrative_horner_field_error=estimate))
    pd.DataFrame(rows).to_csv(HERE/'aperture-scan.csv', index=False)
    assert pole-DEFAULT.tracking_vertical_limit > .075
    assert DEFAULT.tracking_vertical_limit < .9*pole
    return dict(pole_height_over_g=pole, provisional_tracking_limit=.45,
                support_proof_limit=.5, pole_margin_at_tracking_limit=pole-.45,
                note='0.45g is a conservative numerical scope choice, not measured magnet acceptance')


def overlap_study():
    rows = []
    limit = admission(.2, .05)['maximum_full_gap']
    for gap in [.002, .02, .2, limit*(1.-1e-8), limit*(1.+1e-8), .22, .3, .6, 3.]:
        for aperture in [.0, .05, .19]:
            verdict = admission(gap, aperture)
            rho, theta = 2., math.pi/6
            phi = np.linspace(0., theta, 2001)
            r = rho-aperture
            inward = np.minimum(r*np.sin(phi), r*np.sin(theta-phi))
            # Both fringes are active only if BOTH depths are smaller than the
            # inner flat-core threshold. Compare the direct geometry with formula.
            active = ((r*np.sin(phi) < (DEFAULT.inner_start+DEFAULT.inner_transition)*gap) &
                      (r*np.sin(theta-phi) < (DEFAULT.inner_start+DEFAULT.inner_transition)*gap))
            if verdict['accepted']:
                assert not np.any(active)
            depth = r*math.sin(theta/2)
            delta = complex(analytic(-depth/gap, base=1)[0])
            rows.append(dict(g=gap, horizontal_half_aperture=aperture, **verdict,
                             sampled_both_fringe_active=bool(np.any(active)),
                             midpoint_body_deficit=-2.*delta.real))
    assert admission(.2,.05)['accepted']
    assert not admission(.22,.05)['accepted']
    assert not admission(.2,.19)['accepted']
    assert not admission(.2,.05,y_half_aperture=.091)['accepted']
    pd.DataFrame(rows).to_csv(HERE/'overlap-admission.csv', index=False)
    return admission(.2,.05)


def support_study():
    bounds = {side: tail_bound(side, start, width) for side, start, width in [
        ('inner',DEFAULT.inner_start,DEFAULT.inner_transition),
        ('outer',DEFAULT.outer_start,DEFAULT.outer_transition)]}
    combined = dict(
        field=2*max(b['vector_field_bound'] for b in bounds.values()),
        g_jacobian=2*max(b['vector_g_jacobian_frobenius_bound'] for b in bounds.values()),
        g_curl=2*max(b['vector_g_curl_bound'] for b in bounds.values()))
    assert combined['field'] < 1e-14
    assert combined['g_jacobian'] < 1e-12
    assert combined['g_curl'] < 1e-13
    rows, quadrature = [], []
    for side, start, width in [('inner',2.1,.25),('outer',3.4,.5)]:
        for t in np.linspace(start, start+width+1., 121):
            u = -t if side=='inner' else t
            for v in np.linspace(-.5,.5,21):
                for mode in ['scalar','vector']:
                    value = face(u,v,mode)
                    field = np.linalg.norm(value['field_change'])
                    jacobian = np.linalg.norm(value['jacobian_change'])
                    rows.append(dict(side=side,u=u,v=v,mode=mode,field_error=field,
                                     g_jacobian_error=jacobian,residual=abs(value['residual'])))
                    assert field <= bounds[side][mode+'_field_bound']*(1.+1e-12)
                    assert jacobian <= bounds[side][mode+'_g_jacobian_frobenius_bound']*(1.+1e-12)
                    name = 'scalar_g_divergence_bound' if mode=='scalar' else 'vector_g_curl_bound'
                    assert abs(value['residual']) <= bounds[side][name]*(1.+1e-12)
                    if mode=='vector':
                        assert abs(np.trace(value['jacobian'])) < 1e-30
                    else:
                        assert np.max(abs(value['jacobian']-value['jacobian'].T)) < 1e-30
        for t in np.linspace(start+.01*width,start+.99*width,9):
            u = -t if side=='inner' else t
            for v in [.25,.5]:
                base = 1 if side=='inner' else 0
                q32,h32 = potentials(u,v,base,32)
                q64,h64 = potentials(u,v,base,64)
                quadrature.append(dict(side=side,u=u,v=v,Q_error=abs(q32-q64),
                                       H_error=abs(h32-h64)))
    df = pd.DataFrame(rows)
    df.to_csv(HERE/'support-field-scan.csv',index=False)
    qdf = pd.DataFrame(quadrature)
    qdf.to_csv(HERE/'primitive-quadrature.csv',index=False)
    assert qdf.Q_error.max() < 1e-25 and qdf.H_error.max() < 1e-25
    coarse = []
    for mode in ['scalar','vector']:
        # A deliberately loose transition is a negative control: do not mistake
        # a vanishing residual at the tails for an identity in the model.
        for u,v in [(-(COARSE.inner_start+.5*COARSE.inner_transition),.4),
                    (COARSE.outer_start+.5*COARSE.outer_transition,.4)]:
            val = face(u,v,mode,COARSE)
            coarse.append(dict(mode=mode,u=u,v=v,residual=val['residual'],
                               field_error=np.linalg.norm(val['field_change'])))
    assert max(abs(r['residual']) for r in coarse) > 1e-3
    save('negative-controls.json',coarse)
    return dict(per_face=bounds,combined_vector=combined,
                quadrature_max_Q_error=qdf.Q_error.max(),
                quadrature_max_H_error=qdf.H_error.max(),
                sampled_maxima=df.groupby('mode')[['field_error','g_jacobian_error','residual']]
                    .max().to_dict(orient='index'))


def map_study():
    rows, data = [], {}
    for gap in [.2,.02,.002]:
        ref = map6(Bend(g=gap),divisor=10.)
        data[str(gap)] = dict(exact=ref)
        for mode in ['scalar','vector']:
            candidate = map6(SupportedBend(g=gap,mode=mode),divisor=5.)
            fine = map6(SupportedBend(g=gap,mode=mode),divisor=10.)
            difference = np.max(abs(fine['slopes']-ref['slopes']))
            convergence = np.max(abs(candidate['slopes']-fine['slopes']))
            symp = np.max(abs(fine['canonical'].T@J6@fine['canonical']-J6))
            assert difference < 1e-9 and convergence < 1e-9
            rows.append(dict(g=gap,mode=mode,maximum_map_difference=difference,
                             step_refinement_difference=convergence,
                             canonical_symplectic_residual=symp,
                             path_difference=fine['path']-ref['path']))
            data[str(gap)][mode] = fine
            print('map',rows[-1],flush=True)
    # A deliberately permissive support budget must produce detectable optics error.
    coarse = map6(SupportedBend(mode='vector',settings=COARSE),divisor=10.)
    coarse_error = np.max(abs(coarse['slopes']-data['0.2']['exact']['slopes']))
    pd.DataFrame(rows).to_csv(HERE/'support-maps.csv',index=False)
    save('support-full-maps.json',data)
    print('coarse support map error',coarse_error,flush=True)
    assert coarse_error > 1e-6
    return dict(maximum_difference=max(r['maximum_map_difference'] for r in rows),
                maximum_step_refinement=max(r['step_refinement_difference'] for r in rows),
                coarse_support_map_error=coarse_error)


def nonlinear_study():
    rows = []
    for fraction in [.1,.25,.4,.425]:
        q = np.zeros(6);q[2]=.2*fraction
        ref,path,diag = integrate(Bend(),q,divisor=10.,diagnostics=True)
        # Input amplitude is NOT assumed to be the maximum reached amplitude.
        assert diag['max_abs_y_over_g'] < .45
        for mode in ['scalar','vector']:
            supported,p,details = integrate(SupportedBend(mode=mode),q,divisor=10.,diagnostics=True)
            refinement,_,_ = integrate(SupportedBend(mode=mode),q,divisor=20.,diagnostics=True)
            error=np.max(abs(supported-ref))
            fine=np.max(abs(supported-refinement))
            assert error < 1e-10 and fine < 1e-10
            rows.append(dict(initial_y_over_g=fraction,mode=mode,
                             maximum_state_difference=error,step_refinement_difference=fine,
                             y_error=supported[1]-ref[1],path_difference=p-path,
                             max_y_over_g=details['max_abs_y_over_g'],
                             momentum_error=details['max_momentum_norm_error']))
        print('nonlinear',fraction,'passed',flush=True)
    pd.DataFrame(rows).to_csv(HERE/'support-nonlinear.csv',index=False)
    # Probe a launch outside the provisional domain; do not zero its field.
    q=np.zeros(6);q[2]=.2*.45
    _,_,diagnostic=integrate(Bend(),q,divisor=10.,diagnostics=True)
    assert diagnostic['max_abs_y_over_g'] > .45
    return dict(maximum_state_difference=max(r['maximum_state_difference'] for r in rows),
                maximum_step_refinement=max(r['step_refinement_difference'] for r in rows),
                maximum_reached_y_over_g=max(r['max_y_over_g'] for r in rows),
                input_0p45_reached_y_over_g=diagnostic['max_abs_y_over_g'])


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--fields-only',action='store_true')
    args=parser.parse_args()
    archive=HERE.parent/'inputs/opalx-551-reproduction.zip'
    original_hash=json.loads((REFERENCE/'provenance.json').read_text())['archive_sha256']
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==original_hash
    result=dict(settings=asdict(DEFAULT),archive_sha256=original_hash,
                numerical_budgets=dict(field=1e-14,g_jacobian=1e-12,g_curl=1e-13,
                                       map_difference=1e-9,nonlinear_state=1e-10),
                aperture=aperture_study(),overlap=overlap_study(),support=support_study())
    save('field-results.json',result)
    print('Aperture, overlap and tail bounds passed',flush=True)
    if not args.fields_only:
        result['maps']=map_study()
        save('partial-results.json',result)
        result['nonlinear']=nonlinear_study()
        result['all_checks_passed']=True
        save('results.json',result)
    print(json.dumps(scalar(result),indent=2),flush=True)


if __name__=='__main__':
    main()
