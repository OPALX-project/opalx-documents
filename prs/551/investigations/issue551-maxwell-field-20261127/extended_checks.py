#!/usr/bin/env python3
"""Further tests: covariance, both planar faces, strength, nonlinear refinement."""
import json
import math
from pathlib import Path

import numpy as np

from field_model import Bend, integrate, map6

P = Path(__file__).resolve().parent
J6 = np.kron(np.eye(3), [[0., 1.], [-1., 0.]])


def rotation(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0., -s], [0., 1., 0.], [s, 0., c]])


def main():
    result = {}
    b, moved = Bend(), Bend()
    r = np.array([.01, .04, .12])
    rot = rotation(.37)
    shift = np.array([.4, 0., -.3])
    moved.normals = tuple(rot@n for n in b.normals)
    moved.origins = tuple(rot@o+shift for o in b.origins)
    field, j = b.field(r, True)
    field2, j2 = moved.field(rot@r+shift, True)
    result['rotation_translation_field_error'] = float(np.max(abs(field2-rot@field)))
    result['rotation_translation_jacobian_error'] = float(np.max(abs(j2-rot@j@rot.T)))
    assert result['rotation_translation_field_error'] < 1e-13
    assert result['rotation_translation_jacobian_error'] < 1e-12
    # Arbitrary tilted plane normals remain mathematically consistent. This
    # does not establish a MAD-X E1/E2 parser convention or edge-map equivalence.
    tilted = Bend()
    tilted.normals = (rotation(.1)@tilted.normals[0], rotation(-.07)@tilted.normals[1])
    errors = []
    for r in [np.array([.01,.02,.1]), tilted.exit+.03*tilted.normal]:
        _, j = tilted.field(r, True)
        errors.append(max(abs(np.trace(j)), np.max(abs(j-j.T))))
    assert max(errors) < 1e-12
    result['tilted_face_maxwell_residuals'] = errors
    m = map6(tilted, divisor=10.)
    result['tilted_face_canonical_symplectic_residual'] = float(np.max(
        abs(m['canonical'].T@J6@m['canonical']-J6)))
    assert result['tilted_face_canonical_symplectic_residual'] < 2e-9
    # Geometric chart curvature need not be the field/rigidity curvature.
    m = map6(Bend(field_curvature=.55), divisor=10.)
    result['mismatched_strength_canonical_symplectic_residual'] = float(np.max(
        abs(m['canonical'].T@J6@m['canonical']-J6)))
    assert result['mismatched_strength_canonical_symplectic_residual'] < 2e-9
    rays = []
    for fraction in [.1, .25, .4]:
        q = np.zeros(6)
        q[2] = fraction*b.g
        a, pa, da = integrate(b, q, divisor=10., diagnostics=True)
        z, pz, dz = integrate(b, q, divisor=20., diagnostics=True)
        entry = dict(initial_y_over_g=fraction, max_state_step_change=float(np.max(abs(a-z))),
                     path_step_change=float(abs(pa-pz)), **dz)
        assert entry['max_state_step_change'] < 2e-11
        assert entry['path_step_change'] < 2e-11
        assert entry['max_abs_y_over_g'] < .5
        assert entry['max_momentum_norm_error'] < 2e-11
        rays.append(entry)
    result['nonlinear_refinement'] = rays
    result['all_checks_passed'] = True
    (P/'extended_validation.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
