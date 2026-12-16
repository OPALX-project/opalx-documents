"""Export the frozen OPALX launch in a documented cylindrical interchange format."""
import hashlib
import json
from pathlib import Path

import numpy as np


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
PR = STUDY.parent / "prs/693/lumi"
ACTIVE = PR / "inputs/active"
MASS_MEV = 938.2720813
COUNT = 131072
CHARGE_C = 3.33252739872e-6


def main():
    manifest = json.loads((STUDY / "common/manifest.json").read_text())["sources"]
    inputs = {
        "lattice.in": ACTIVE / "lattice.in",
        "reference-path.dat": ACTIVE / "emittance-50/reference-path.dat",
        "emittance-50/benchmark.in": ACTIVE / "emittance-50/emittance-50-prod.in",
        "emittance-50/particles.dat": ACTIVE / "emittance-50-particles.dat",
        "emittance-50/labels.npz": ACTIVE / "analysis/emittance-50-source-labels.npz",
        "emittance-50/original-case.json": PR / "metadata/active/emittance-50/emittance-50-prod.json",
    }
    for key, path in inputs.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest[key]["sha256"], path
    phase = np.loadtxt(inputs["emittance-50/particles.dat"], skiprows=2)
    assert phase.shape == (COUNT, 6) and np.isfinite(phase).all()
    x, ux, y, uy, z, uz = phase.T
    radial_x = x + 12.0
    radius = np.hypot(radial_x, z)
    theta = np.arctan2(z, radial_x)
    cos_theta = np.cos(theta)
    sin_theta = np.sin(theta)
    ur = ux * cos_theta + uz * sin_theta
    utheta = -ux * sin_theta + uz * cos_theta
    u2 = ur**2 + utheta**2 + uy**2
    energy = MASS_MEV * u2 / (1 + np.sqrt(1 + u2))
    assert np.all(utheta > 0)
    reconstructed = np.column_stack((
        radius * cos_theta - 12, ur * cos_theta - utheta * sin_theta,
        y, uy, radius * sin_theta, ur * sin_theta + utheta * cos_theta,
    ))
    max_error = float(np.max(np.abs(reconstructed - phase)))
    assert max_error < 1e-13
    with np.load(inputs["emittance-50/labels.npz"]) as labels:
        order = np.argsort(labels["source_row"])
        ids = labels["source_row"][order]
        assert np.array_equal(ids, np.arange(COUNT))
        s_initial = labels["s_initial_m"][order]
        delta_energy = labels["delta_E_initial_MeV"][order]
    np.testing.assert_allclose(energy - 300, delta_energy, rtol=0, atol=1e-10)
    assert abs(energy.mean() - 300) < 1e-10 and abs(energy.std() - 0.6) < 1e-10
    assert abs(s_initial.std() - 1.5) < 0.002

    output = HERE / "shared-ensemble.npz"
    np.savez_compressed(
        output, source_row=ids, radius_m=radius, azimuth_rad=theta, vertical_m=y,
        p_radial_over_mc=ur, p_azimuth_over_mc=utheta, p_vertical_over_mc=uy,
        kinetic_energy_MeV=energy, s_initial_m=s_initial, launch_time_s=0.0,
        charge_per_macroparticle_C=CHARGE_C / COUNT,
    )
    print(f"Checked {len(inputs)} snapshot hashes. Exported {COUNT} particles to {output}")
    print(f"Mean kinetic energy {energy.mean():.9f} MeV, rms {energy.std():.9f} MeV")
    print(f"RMS initial s {s_initial.std():.9f} m, max Cartesian round-trip error {max_error:.3g}")


if __name__ == "__main__":
    main()
