"""Independent SI-free tensor references; run with ~/.venv-h6/bin/python.

Uses SciPy QUADPACK directly on the dimensional s integral, independently of
production's finite-interval depolarization integrand and embedded 7/15 rule.
No production source is imported. Output is saved beside this script.
"""
import json
from math import erf, exp, inf, pi, prod, sqrt
from pathlib import Path

import scipy
from scipy.integrate import quad

variances = (1.0, 4.0, 16.0)
volume = sqrt(prod(variances))
factors = []
for i in range(3):
    value, error = quad(
        lambda s: volume / (2 * (variances[i] + s)
                             * sqrt(prod(v + s for v in variances))),
        0, inf, epsabs=2e-14, epsrel=2e-13,
    )
    factors.append({"value": value, "estimated_error": error})
assert abs(sum(x["value"] for x in factors) - 1) < 2e-13

root = sqrt(2 / pi)
def radial_integrand(t):
    density = root * t * exp(-t*t/2)
    return density * (erf(t/sqrt(2)) - density) / 3

rms, rms_error = quad(radial_integrand, 0, inf, epsabs=2e-14, epsrel=2e-13)
expected = 1 / (6 * sqrt(pi))
assert abs(rms - expected) < 2e-14
result = {
    "scipy_version": scipy.__version__,
    "variances": variances,
    "triaxial_depolarization": factors,
    "gaussian_sphere_rms_coefficient_per_kQ_over_sigma_cubed": rms,
    "radial_average_error_estimate": rms_error,
    "gaussian_sphere_core_to_rms_ratio": (root/3) / rms,
}
path = Path(__file__).with_name("independent-references.json")
path.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps(result, indent=2))
