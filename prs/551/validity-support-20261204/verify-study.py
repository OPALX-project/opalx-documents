#!/usr/bin/env python3
"""Independent local checks and saved-result verification for the scope study."""
import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import quad

from support_model import (
    Bend, COARSE, DEFAULT, SupportedBend, admission, analytic, face, integrate,
)

HERE=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--saved-only',action='store_true')
    args=parser.parse_args()
    data=json.loads((HERE/'results.json').read_text())
    assert data['all_checks_passed']
    assert data['maps']['maximum_difference'] < data['numerical_budgets']['map_difference']
    assert data['nonlinear']['maximum_state_difference'] < data['numerical_budgets']['nonlinear_state']
    assert data['nonlinear']['maximum_reached_y_over_g'] < .45
    if args.saved_only:
        print('Saved validity/support acceptance checks passed.')
        return
    # Make the potential corrections large in a negative control so an incorrect
    # Jacobian cannot hide under roundoff in a physically negligible tail.
    derivatives=[]
    for mode in ['scalar','vector']:
        bend=SupportedBend(mode=mode,settings=COARSE,quadrature_order=64)
        for u in [-(COARSE.inner_start+.5*COARSE.inner_transition),
                  COARSE.outer_start+.5*COARSE.outer_transition]:
            r=np.array([.01,.4*bend.g,-u*bend.g])
            field,j=bend.field(r,True)
            errors=[]
            for step in [1e-4,5e-5,2.5e-5]:
                h=step*bend.g
                matrix=[]
                for axis in np.eye(3):
                    matrix.append((bend.field(r+h*axis)-bend.field(r-h*axis))/(2*h))
                difference=np.max(abs(np.array(matrix).T-j))
                errors.append(float(difference))
            assert errors[-1] < 2e-6
            if mode=='vector':
                assert abs(np.trace(j)) < 1e-13
            else:
                assert np.max(abs(j-j.T)) < 1e-13
            derivatives.append(dict(mode=mode,u=u,errors=errors))
    # Boundary values and first derivatives match the analytic/uniform limits:
    # quintic taper -> C2 potential and C1 field. No surface delta sources.
    joins=[]
    for mode in ['scalar','vector']:
        for knot in [-2.35,-2.1,3.4,3.9]:
            left=face(knot-1e-7,.45,mode)
            right=face(knot+1e-7,.45,mode)
            error=np.linalg.norm(left['field_change']-right['field_change'])
            derivative=np.linalg.norm(left['jacobian_change']-right['jacobian_change'])
            assert error < 1e-18 and derivative < 1e-15
            joins.append(dict(mode=mode,knot=knot,field_change=error,
                              g_jacobian_change=derivative))
    # Verify per-face total integral and effective-boundary area. Floating-point
    # quadrature cannot resolve the analytic sub-roundoff tail perturbations.
    integrals=[]
    for mode in ['scalar','vector']:
        fun=lambda u: face(u,0.,mode)['by']
        intervals=[(-2.35,-2.1),(-2.1,0.),(0.,3.4),(3.4,3.9)]
        k=sum(quad(lambda u: fun(u)*(1.-fun(u)),a,b,epsabs=2e-14,epsrel=2e-13)[0]
              for a,b in intervals)
        area=sum(quad(lambda u: fun(u)-(1. if u<0. else 0.),a,b,
                      epsabs=2e-14,epsrel=2e-13)[0] for a,b in intervals)
        assert abs(k-.3694584829661687)<3e-13
        assert abs(area-7.342047089298198e-6)<3e-13
        integrals.append(dict(mode=mode,K=k,efb_offset_over_g=area))
    # Reversal of both geometry and field bend sign must mirror the support model.
    from support_model import map6
    pos=map6(SupportedBend(),divisor=10.)
    neg=map6(SupportedBend(h=-.5,theta=-math.pi/6),divisor=10.)
    mirror=np.diag([-1.,-1.,1.,1.,1.,1.])
    sign_error=np.max(abs(neg['slopes']-mirror@pos['slopes']@mirror))
    assert sign_error<1e-11
    # Domain guard is diagnostic, never multiplication by a field mask.
    class Monitor(SupportedBend):
        def field(self,r,**kw):
            self.maximum_query_y=max(getattr(self,'maximum_query_y',0.),abs(r[1])/self.g)
            return super().field(r,**kw)
    monitor=Monitor()
    q=np.zeros(6);q[2]=.425*.2
    _,_,diag=integrate(monitor,q,divisor=10.,diagnostics=True)
    assert monitor.maximum_query_y < .45
    result=dict(derivative_checks=derivatives,join_checks=joins,integrals=integrals,
                bend_sign_mirror_error=float(sign_error),
                max_y_over_g_including_solver_queries=monitor.maximum_query_y,
                all_checks_passed=True)
    (HERE/'independent-checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
