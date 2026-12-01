#!/usr/bin/env python3
"""Standalone analytic face-normal dipole candidate; not production OPALX.

Dimensionless field b=B/B0. A pole-free local harmonic extension of a real
Enge profile. Two faces are combined linearly, with no clipping or min switch.
This is a local aperture model, not a globally localized magnet solution.
"""
from dataclasses import dataclass
import cmath
import math

import numpy as np
from scipy.integrate import quad, solve_ivp

C = (.478959, 1.911289, -1.185953, 1.630554, -1.082657, .318111)
EY = np.array([0., 1., 0.])


def profile(z, width, shift=0.):
    """Return analytic f(z), df/dz with stable complex logistic evaluation."""
    u = complex(z)/width + shift
    p, dp = complex(C[-1]), 0j
    for c in C[-2::-1]:
        dp = dp*u+p
        p = p*u+c
    if p.real >= 0.:
        e = cmath.exp(-p)
        f = e/(1.+e)
    else:
        e = cmath.exp(p)
        f = 1./(1.+e)
    return f, -dp/width * e/(1.+e)**2


def profile_jet(d, width, order, shift=0.):
    """Taylor coefficients f^(j)(d)/j!, using real formal power series."""
    u = d/width+shift
    p = np.zeros(order+1)
    for j in range(min(order, 5)+1):
        p[j] = sum(C[i]*math.comb(i, j)*u**(i-j) for i in range(j, 6))/width**j
    sign = -1. if p[0] >= 0. else 1.
    e = np.zeros(order+1)
    e[0] = math.exp(sign*p[0])
    for n in range(1, order+1):
        e[n] = sum(j*sign*p[j]*e[n-j] for j in range(1, n+1))/n
    inv = np.zeros(order+1)
    inv[0] = 1./(1.+e[0])
    for n in range(1, order+1):
        inv[n] = -sum(e[j]*inv[n-j] for j in range(1, n+1))/(1.+e[0])
    if sign < 0.:
        inv[1:] *= -1.
        inv[0] = e[0]/(1.+e[0])
    return inv


@dataclass
class Bend:
    g: float = .2
    h: float = .5
    theta: float = math.pi/6
    width_scale: float = 1.
    shift: float = 0.
    field_curvature: float | None = None

    def __post_init__(self):
        if self.g <= 0 or self.width_scale <= 0 or self.h == 0 or self.theta/self.h <= 0:
            raise ValueError("Positive gap, width and body length required")
        self.length = self.theta/self.h
        c, s = math.cos(self.theta), math.sin(self.theta)
        self.start = np.array([0., 0., -1.])
        self.exit = np.array([(c-1.)/self.h, 0., s/self.h])
        self.normal = np.array([-s, 0., c])
        self.xaxis = np.array([c, 0., s])
        self.end = self.exit+self.normal
        self.normals = (np.array([0., 0., -1.]), self.normal)
        self.origins = (np.zeros(3), self.exit)
        self.width = self.g*self.width_scale
        self.hB = self.h if self.field_curvature is None else self.field_curvature

    def field(self, r, jacobian=False, taylor=None):
        y = r[1]
        terms, derivatives = [], []
        for n, origin in zip(self.normals, self.origins):
            d = float(np.dot(r-origin, n))
            if taylor is None:
                f, q = profile(complex(d, y), self.width, self.shift)
            else:
                # This paired truncation is the gradient of a truncated scalar
                # potential: By through y^(2N), Bn through y^(2N+1).
                a = profile_jet(d, self.width, 2*taylor+1, self.shift)
                f = complex(sum((-1.)**k*a[2*k]*y**(2*k) for k in range(taylor+1)),
                            sum((-1.)**k*a[2*k+1]*y**(2*k+1) for k in range(taylor+1)))
            terms.append((f, n))
            if jacobian:
                if taylor is not None:
                    raise ValueError("Exact Jacobian is provided for analytic field only")
                derivatives.append(np.outer(EY, q.real*n-q.imag*EY)
                                   + np.outer(n, q.imag*n+q.real*EY))
        # Preserve tiny exterior fields when the other profile rounds to one.
        a, b = terms[0][0].real, terms[1][0].real
        by = a-(1.-b) if a <= b else b-(1.-a)
        field = by*EY + sum((f.imag*n for f, n in terms), np.zeros(3))
        return (field, sum(derivatives)) if jacobian else field

    def potential(self, r):
        """Scalar potential divided by B0 [m]; its gradient is b = B/B0."""
        y = r[1]
        return sum(quad(lambda eta: profile(complex(float(np.dot(r-o, n)), eta),
                                            self.width, self.shift)[0].real,
                        0., y, epsabs=2e-14, epsrel=2e-13)[0]
                   for n, o in zip(self.normals, self.origins))-y


def cross_matrix(v):
    return np.array([[0., -v[2], v[1]], [v[2], 0., -v[0]], [-v[1], v[0], 0.]])


def rhs(w, bend, p_over_mc=490.23677597553325, jacobian=False, taylor=None):
    k = w[3:6]
    mag = np.linalg.norm(k)
    u = k/mag
    if jacobian:
        b, db = bend.field(w[:3], jacobian=True)
    else:
        b = bend.field(w[:3], taylor=taylor)
    a = p_over_mc
    ratio = math.sqrt(1.+a*a*mag*mag)/(mag*math.sqrt(1.+a*a))
    f = np.r_[u, bend.hB*np.cross(u, b), ratio]
    if not jacobian:
        return f
    duk = (np.eye(3)-np.outer(u, u))/mag
    j = np.zeros((7, 7))
    j[:3, 3:6] = duk
    j[3:6, :3] = bend.hB*cross_matrix(u) @ db
    j[3:6, 3:6] = -bend.hB*cross_matrix(b) @ duk
    j[6, 3:6] = -u/(mag*mag*math.sqrt(1.+a*a)*math.sqrt(1.+a*a*mag*mag))
    return f, j


def initial(q):
    direction = np.array([q[1], q[3], 1.])
    direction /= np.linalg.norm(direction)
    return np.r_[q[0], q[2], -1., (1.+q[5])*direction, -q[4]]


def integrate(bend, q=None, divisor=10., point=None, normal=None, variational=False,
              fixed_path=None, taylor=None, diagnostics=False):
    q = np.zeros(6) if q is None else np.array(q)
    w0 = initial(q)
    if variational:
        if np.any(q != 0):
            raise ValueError("Variational launch currently uses the design incoming ray")
        a = np.zeros((7, 6))
        a[0, 0], a[3, 1], a[1, 2], a[4, 3], a[6, 4], a[5, 5] = 1., 1., 1., 1., -1., 1.
        w0 = np.r_[w0, a.ravel()]
    point = bend.end if point is None else np.array(point)
    normal = bend.normal if normal is None else np.array(normal)

    def fun(l, w):
        if not variational:
            return rhs(w, bend, taylor=taylor)
        f, j = rhs(w[:7], bend, jacobian=True)
        return np.r_[f, (j @ w[7:].reshape(7, 6)).ravel()]

    def stop(l, w):
        return np.dot(w[:3]-point, normal)
    stop.terminal, stop.direction = True, 1
    sol = solve_ivp(fun, (0., 5. if fixed_path is None else fixed_path), w0,
                    method="DOP853", rtol=2e-12, atol=2e-14,
                    max_step=bend.width/divisor,
                    events=stop if fixed_path is None else None)
    if not sol.success:
        raise RuntimeError(sol.message)
    if fixed_path is None:
        if len(sol.t_events[0]) != 1:
            raise RuntimeError("Ray did not reach output plane")
        end = sol.y_events[0][0]
        path = sol.t_events[0][0]
    else:
        end, path = sol.y[:, -1], sol.t[-1]
    if variational:
        f = rhs(end[:7], bend)
        a = end[7:].reshape(7, 6)
        if fixed_path is None:
            # Event-section correction: shadows meet the SAME plane at their own path/time.
            a = a-np.outer(f, normal @ a[:3, :]) / float(normal @ f[:3])
        return end[:7], a, float(path)
    if diagnostics:
        return end[:7], float(path), dict(max_abs_y_over_g=float(np.max(abs(sol.y[1]))/bend.g),
                                         max_momentum_norm_error=float(np.max(abs(
                                             np.linalg.norm(sol.y[3:6], axis=0)-(1.+q[5])))),
                                         rhs_evaluations=sol.nfev)
    return end[:7], float(path)


def encode(w, xaxis, normal, canonical=False):
    k, mag = w[3:6], np.linalg.norm(w[3:6])
    den = float(k@normal)
    a = float(k@xaxis)
    b = float(k@EY)
    # At reference |k|=1, d[Delta E/(beta0*c*p0)]/d|k| = 1.
    if canonical:
        pmc = 490.23677597553325
        gamma = math.sqrt(1.+pmc*pmc)
        # Rationalized energy difference avoids cancellation near |k|=1.
        energy = gamma*(mag*mag-1.)/(math.sqrt(1.+pmc*pmc*mag*mag)+gamma)
        return np.array([w[:3]@xaxis, a, w[1], b, -w[6], energy])
    return np.array([w[:3]@xaxis, a/den, w[1], b/den, -w[6], mag-1.])


def output_jacobian(w, xaxis, normal, canonical=False):
    j = np.zeros((6, 7))
    j[0, :3], j[2, :3] = xaxis, EY
    k, mag = w[3:6], np.linalg.norm(w[3:6])
    if canonical:
        j[1, 3:6], j[3, 3:6] = xaxis, EY
        pmc = 490.23677597553325
        j[5, 3:6] = math.sqrt(1.+pmc*pmc)/math.sqrt(1.+pmc*pmc*mag*mag)*k
    else:
        den = float(k@normal)
        j[1, 3:6] = (xaxis*den-normal*(k@xaxis))/den**2
        j[3, 3:6] = (EY*den-normal*k[1])/den**2
        j[5, 3:6] = k/mag
    j[4, 6] = -1.
    return j


def map6(bend, divisor=10., matched_path=False):
    if matched_path:
        ref, _ = integrate(bend, divisor=divisor, fixed_path=2.+bend.length)
        normal = ref[3:6]/np.linalg.norm(ref[3:6])
        xaxis = np.cross(EY, normal)
        point = ref[:3]
    else:
        normal, xaxis, point = bend.normal, bend.xaxis, bend.end
    w, a, path = integrate(bend, divisor=divisor, point=point, normal=normal, variational=True)
    return dict(reference=w, path=path, normal=normal, xaxis=xaxis, point=point,
                slopes=output_jacobian(w, xaxis, normal) @ a,
                canonical=output_jacobian(w, xaxis, normal, canonical=True) @ a)
