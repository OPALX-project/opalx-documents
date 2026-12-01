#!/usr/bin/env python3
"""Independent polar closed-orbit and linear optics check of the PyFFA field.

Equations follow FFAG_track.FunctionForSEOUnified. Vertical fields use the
median-plane Maxwell derivatives. One-cell phase advances resolve integer tunes.
"""
import argparse
import json
import math
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root
from scipy.special import expit
from reproduce import R0, MASS, K, SPIRAL, CELL, WIDTHS, FRINGE

PERIOD = math.radians(CELL)


class Model:
    def __init__(self, energy, literal=False, step=.001):
        self.brho = math.sqrt(energy*.001*(energy*.001+2*MASS))/.299792458
        self.literal, self.step = literal, step
        # Reproduce FFAG_Field.calculate_s and its sixth-degree polynomial fit.
        r_axis = np.linspace(10.8, 12.2, int((12.2-10.8)/.001)+1)
        s = np.r_[0., np.cumsum(math.tan(SPIRAL)/r_axis[1:]*np.diff(r_axis))]
        self.poly = np.polyfit(r_axis, s, 6)
        self.dpoly = np.polyder(self.poly)
        cursor, magnets = 0., []
        for width, strength in zip(WIDTHS, (0.,1.65,0.,-1.65*.465074,0.)):
            if strength:
                magnets.append((math.radians(cursor),math.radians(cursor+width),
                                16/(math.radians(width)*FRINGE),strength))
            cursor += width
        self.magnets = magnets

    def field(self, r, theta):
        if self.literal:
            shift = np.polyval(self.poly,r)
            ds = np.polyval(self.dpoly,r)
            phi = (theta-shift)%PERIOD
            copies = (0,)
        else:
            shift, ds = math.tan(SPIRAL)*math.log(r/R0), math.tan(SPIRAL)/r
            phi = (theta-shift)%PERIOD
            copies = (-1,0,1)
        f, df = 0.,0.
        for a,b,k,strength in self.magnets:
            for image in copies:
                x = phi+image*PERIOD
                lo,hi = expit(k*(x-a)),expit(-k*(x-b))
                f += strength*lo*hi
                df += strength*k*lo*hi*(hi-lo)
        scale = (r/R0)**K
        return scale*f, scale*(K/r*f-ds*df), scale*df

    def rhs(self, theta, state):
        r,u = state[:2]
        v = math.sqrt(1-u*u)
        b,br,bphi = self.field(r,theta)
        orbit = [r*u/v, v-r*b/self.brho]
        if len(state)==2:
            return orbit
        ah = np.array([[u/v,r/v**3],[-(b+r*br)/self.brho,-u/v]])
        av = np.array([[0.,r/v],[(r*br-u/v*bphi)/self.brho,0.]])
        return np.r_[orbit,(ah@state[2:6].reshape(2,2)).ravel(),
                     (av@state[6:10].reshape(2,2)).ravel(),r/v]

    def integrate(self, state):
        return solve_ivp(self.rhs,(0,PERIOD),state,method='DOP853',
                         rtol=2e-11,atol=2e-12,max_step=self.step).y[:,-1]

    def solve(self):
        solution = root(lambda x:self.integrate(x)-x,[11.34,.13],tol=1e-10)
        assert solution.success or np.max(np.abs(solution.fun))<1e-10
        result = self.integrate(np.r_[solution.x,np.eye(2).ravel(),np.eye(2).ravel(),0.])
        matrices = [result[2:6].reshape(2,2),result[6:10].reshape(2,2)]
        tunes = [16*math.acos(np.trace(m)/2)/(2*math.pi) for m in matrices]
        return dict(model='literal_pyffa' if self.literal else 'exact_log_periodic',
                    radius_m=float(solution.x[0]),pr_over_p=float(solution.x[1]),
                    residual=solution.fun.tolist(),tunes=tunes,
                    circumference_m=float(16*result[10]),
                    cell_matrices=[m.tolist() for m in matrices],
                    determinants=[float(np.linalg.det(m)) for m in matrices])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--energy',type=float,default=300.)
    p.add_argument('--literal',action='store_true')
    p.add_argument('--step',type=float,default=.001)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    result=Model(a.energy,a.literal,a.step).solve()
    result.update(energy_MeV=a.energy,max_step_rad=a.step)
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
