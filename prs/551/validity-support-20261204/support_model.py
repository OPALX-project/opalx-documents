#!/usr/bin/env python3
"""Standalone bounded-support experiments; no production OPALX changes.

Scalar-potential blending preserves curl=0; vector-potential blending preserves
div=0. Both are approximations to the archived analytic reference in the tails.
All normalized tail coordinates use the fixed profile width g (no FINT fitting).
"""
from dataclasses import dataclass
from functools import lru_cache
import math
from pathlib import Path
import sys

import numpy as np
from numpy.polynomial import Polynomial
from numpy.polynomial.legendre import leggauss

REFERENCE = Path(__file__).resolve().parents[1]/'investigations/issue551-maxwell-field-20261127'
sys.path.insert(0, str(REFERENCE))
from field_model import Bend, C, EY, integrate, map6  # noqa: E402

P = Polynomial(C)


@dataclass(frozen=True)
class Settings:
    inner_start: float = 2.1
    inner_transition: float = .25
    outer_start: float = 3.4
    outer_transition: float = .5
    proof_vertical_limit: float = .5
    tracking_vertical_limit: float = .45


DEFAULT = Settings()
COARSE = Settings(inner_start=1.0, outer_start=1.5)


def analytic(z, base=0):
    """Complex profile relative to baseline 0 or 1 and derivative w.r.t. z/g."""
    z = np.asarray(z, dtype=complex)
    p = np.polynomial.polynomial.polyval(z, C)
    dp = np.polynomial.polynomial.polyval(z, P.deriv().coef)
    positive = p.real >= 0.
    e = np.exp(np.where(positive, -p, p))
    den = 1.+e
    if base == 0:
        delta = np.where(positive, e/den, 1./den)
    else:
        # Avoid cancellation in f-1 deep inside the magnet.
        delta = np.where(positive, -1./den, -e/den)
    q = -dp*e/den**2
    return delta, q


@lru_cache(maxsize=None)
def nodes(order):
    return leggauss(order)


def quadrature(function, lower, upper, order):
    x, w = nodes(order)
    sample = .5*(lower+upper)+.5*(upper-lower)*x
    return .5*(upper-lower)*np.dot(w, function(sample))


def transition(u, settings=DEFAULT):
    """Return baseline, chi, dchi/du, d2chi/du2. Quintic gives a C1 field."""
    if u <= -settings.inner_start-settings.inner_transition:
        return 1, 0., 0., 0.
    if u < -settings.inner_start:
        base, width = 1, settings.inner_transition
        t = (u+settings.inner_start+width)/width
        direction = 1.
    elif u <= settings.outer_start:
        return 0, 1., 0., 0.
    elif u < settings.outer_start+settings.outer_transition:
        base, width = 0, settings.outer_transition
        t = (u-settings.outer_start)/width
        direction = -1.
    else:
        return 0, 0., 0., 0.
    smooth = t**3*(10.-15.*t+6.*t*t)
    first = 30.*t*t*(1.-t)**2
    second = 60.*t*(1.-t)*(1.-2.*t)
    return (base, smooth if direction > 0 else 1.-smooth,
            direction*first/width, direction*second/width**2)


def potentials(u, v, base, order=32):
    """Q=Phi/g and H=A_t/g relative to a uniform baseline in a remote tail.

    The real primitive is anchored at u=+6 (outside) or -6 (inside); analytic
    tails there underflow in double precision. No primitive is fitted to maps.
    """
    vertical = quadrature(lambda eta: analytic(u+1j*eta, base)[0], 0., v, order)
    q = float(vertical.real)
    if base == 0:
        real = -quadrature(lambda t: analytic(t, base)[0].real, u, 6., order)
    else:
        real = quadrature(lambda t: analytic(t, base)[0].real, -6., u, order)
    h = float(real-vertical.imag)
    return q, h


def face(u, v, mode='vector', settings=DEFAULT, order=32):
    """Return By, Bn, dimensionless local Jacobian and stable error/residuals.

    Local rows/columns are (y,n). The Jacobian is g*d(B/B0)/d(y,d).
    Differences are evaluated algebraically to resolve sub-roundoff tail errors.
    """
    base, chi, cp, cpp = transition(u, settings)
    # Choose the numerically stable asymptotic baseline even beyond the transition.
    if u < -settings.inner_start:
        base = 1
    delta, q = analytic(complex(u, v), base)
    delta, q = complex(delta), complex(q)
    by, bn = base+chi*delta.real, chi*delta.imag
    local = np.array([[-chi*q.imag, chi*q.real],
                      [chi*q.real, chi*q.imag]])
    change = np.array([(chi-1.)*delta.real, (chi-1.)*delta.imag])
    dj = (chi-1.)*np.array([[-q.imag, q.real], [q.real, q.imag]])
    residual = 0.
    if cp != 0. or cpp != 0.:
        potential, vector = potentials(u, v, base, order)
        if mode == 'scalar':
            bn += cp*potential
            local[0,1] += cp*delta.real
            local[1,0] += cp*delta.real
            local[1,1] += 2.*cp*delta.imag+cpp*potential
            change[1] += cp*potential
            dj += np.array([[0., cp*delta.real],
                            [cp*delta.real, 2.*cp*delta.imag+cpp*potential]])
            residual = 2.*cp*delta.imag+cpp*potential  # g*div b
        elif mode == 'vector':
            by += cp*vector
            local[0,0] -= cp*delta.imag
            local[0,1] += 2.*cp*delta.real+cpp*vector
            local[1,1] += cp*delta.imag
            change[0] += cp*vector
            dj += np.array([[-cp*delta.imag, 2.*cp*delta.real+cpp*vector],
                            [0., cp*delta.imag]])
            residual = -2.*cp*delta.real-cpp*vector  # g*curl along face tangent
        else:
            raise ValueError(mode)
    return dict(by=by, bn=bn, jacobian=local, field_change=change,
                jacobian_change=dj, residual=residual)


class SupportedBend(Bend):
    def __init__(self, mode='vector', settings=DEFAULT, quadrature_order=32, **kwargs):
        super().__init__(**kwargs)
        if self.width_scale != 1. or self.shift != 0.:
            raise ValueError('This study covers the unmodified fixed profile only')
        self.mode, self.settings, self.quadrature_order = mode, settings, quadrature_order

    def field(self, r, jacobian=False, taylor=None):
        if taylor is not None:
            raise ValueError('Taylor comparison belongs to the archived study')
        bys, others, jacobians = [], [], []
        for n, origin in zip(self.normals, self.origins):
            u = float(np.dot(r-origin, n)/self.g)
            value = face(u, float(r[1]/self.g), self.mode, self.settings,
                         self.quadrature_order)
            bys.append(value['by'])
            others.append(value['bn']*n)
            if jacobian:
                j = value['jacobian']/self.g
                jacobians.append(np.outer(EY, j[0,0]*EY+j[0,1]*n)
                                 + np.outer(n, j[1,0]*EY+j[1,1]*n))
        by = bys[0]-(1.-bys[1]) if bys[0] <= bys[1] else bys[1]-(1.-bys[0])
        field = by*EY+sum(others, np.zeros(3))
        return (field, sum(jacobians)) if jacobian else field


def tail_bound(side, start, transition_width, aperture=.5):
    """Conservative global bound for all t>=start and |y|/g<=aperture.

    For these tail starts P'' and P'''' have known signs. Dropping the favorable
    y^4 term gives L(t), a lower bound on |Re P|. Nonnegative coefficients after
    shifting t=start+s prove L(t)>=L(start)+L'(start)*s for every s>=0.
    """
    minus = Polynomial([0., -1.])
    if side == 'outer':
        lower = P-.5*aperture**2*P.deriv(2)
        sign2, sign4 = P.deriv(2), P.deriv(4)
    else:
        lower = -P(minus)+.5*aperture**2*P.deriv(2)(minus)
        sign2, sign4 = -P.deriv(2)(minus), -P.deriv(4)(minus)
    shifted = lower(Polynomial([start,1.])).coef
    s2, s4 = sign2(Polynomial([start,1.])).coef, sign4(Polynomial([start,1.])).coef
    assert np.min(shifted) >= 0. and np.min(s2) >= 0. and np.min(s4) >= 0.
    value, slope = float(lower(start)), float(lower.deriv()(start))
    assert value > 0. and slope >= 4./(start+aperture)
    exponential = math.exp(-value)
    eps = exponential/(1.-exponential)
    derivative = sum(i*abs(C[i])*(start+aperture)**(i-1) for i in range(1,6))
    qbound = derivative*exponential/(1.-exponential)**2
    hbound = eps*(1./slope+aperture)
    phibound = eps*aperture
    s1, s2 = 1.875/transition_width, (10.*math.sqrt(3.)/3.)/transition_width**2
    vector_field = eps+s1*hbound
    scalar_field = eps+s1*phibound
    vector_residual = 2.*s1*eps+s2*hbound
    scalar_residual = 2.*s1*eps+s2*phibound
    vj = np.array([[qbound+s1*eps, qbound+2.*s1*eps+s2*hbound],
                   [qbound, qbound+s1*eps]])
    sj = np.array([[qbound, qbound+s1*eps],
                   [qbound+s1*eps, qbound+2.*s1*eps+s2*phibound]])
    return dict(side=side, start=start, transition_width=transition_width,
                lower_exponent=value, exponent_slope=slope, epsilon=eps,
                potential_Q_bound=phibound, potential_H_bound=hbound,
                scalar_field_bound=scalar_field, vector_field_bound=vector_field,
                scalar_g_jacobian_frobenius_bound=float(np.linalg.norm(sj)),
                vector_g_jacobian_frobenius_bound=float(np.linalg.norm(vj)),
                scalar_g_divergence_bound=scalar_residual,
                vector_g_curl_bound=vector_residual,
                shifted_polynomial_coefficients=shifted.tolist())


def admission(g, x_half_aperture, radius=2., theta=math.pi/6,
              settings=DEFAULT, y_half_aperture=None):
    """Conservative separated-face beam-tube test for 0<|theta|<=pi/2."""
    if not (g > 0. and radius > 0. and 0. < abs(theta) <= math.pi/2):
        return dict(accepted=False, reason='Unsupported geometry')
    if not (0. <= x_half_aperture < radius):
        return dict(accepted=False, reason='Radial domain reaches curvature center')
    required = (settings.inner_start+settings.inner_transition)*g
    depth = (radius-x_half_aperture)*math.sin(abs(theta)/2.)
    maximum_g = depth/(settings.inner_start+settings.inner_transition)
    maximum_x = radius-required/math.sin(abs(theta)/2.)
    vertical = settings.tracking_vertical_limit*g
    accepted = depth > required and (y_half_aperture is None or y_half_aperture <= vertical)
    return dict(accepted=bool(accepted), minimum_midplane_depth=depth,
                required_flat_core_depth=required, depth_margin=depth-required,
                maximum_full_gap=maximum_g, maximum_horizontal_half_aperture=maximum_x,
                provisional_vertical_half_domain=vertical,
                reason='Accepted' if accepted else 'No separated flat core or vertical domain exceeded')
