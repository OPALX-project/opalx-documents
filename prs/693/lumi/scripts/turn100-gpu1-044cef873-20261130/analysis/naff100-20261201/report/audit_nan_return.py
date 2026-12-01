"""Read-only audit of saved NAFF failures; never changes production estimates.

Loads exact frozen DBA library function bodies via AST, omitting only the
optional numba decorator to run in the approved local Python environment.
Reports whether the documented no-bracket return explains the saved NaNs.
"""
import argparse
import ast
import hashlib
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd


EXPECTED = {
    "optimize.py": "a163f45eed491b58a08965da79dc5451729ce0036d72ef11555bfe6dabe1d427",
    "naff.py": "7eb0d7ead45d403563f64b007818291100c2f8b87cb5ba00017911e2d712892b",
}


def bodies(path, names, namespace):
    tree = ast.parse(path.read_text())
    selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in selected} == set(names)
    for node in selected:
        node.decorator_list = []
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), "exec"), namespace)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("signals", type=Path)
    parser.add_argument("--library", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    hashes = {}
    for filename, expected in EXPECTED.items():
        hashes[filename] = hashlib.sha256((args.library / filename).read_bytes()).hexdigest()
        assert hashes[filename] == expected
    namespace = {"np": np, "math": math}
    bodies(args.library / "optimize.py", ["expArray", "laskar_dfft", "newton_method"], namespace)
    bodies(args.library / "naff.py", ["_fft_f0_estimate"], namespace)
    bodies(args.library / "windowing.py", ["hann"], namespace)
    hashes["windowing.py"] = hashlib.sha256((args.library / "windowing.py").read_bytes()).hexdigest()
    rows = []
    files = sorted(args.signals.rglob("calibration-signals-50-0-*.npz"))
    assert files, "No saved calibration signals found"
    for filename in files:
        with np.load(filename) as data:
            axis = str(data["axis"])
            for particle_id, signal, saved in zip(data["id"], data["signal"], data["frequency"]):
                assert np.isfinite(signal).all()
                n = np.arange(len(signal), dtype=np.int32)
                windowed = signal * namespace["hann"](n, order=2)
                seed, resolution = namespace["_fft_f0_estimate"](windowed)
                if seed >= .5:
                    seed = -(1. - seed)
                # Same ten derivative sign brackets as frozen newton_method.
                lower = seed - resolution
                bracket_count = 0
                for _ in range(10):
                    upper = lower + resolution / 5
                    a, da = namespace["laskar_dfft"](lower, n, windowed)
                    b, db = namespace["laskar_dfft"](upper, n, windowed)
                    derivative_lower = a.real * da.real + a.imag * da.imag
                    derivative_upper = b.real * db.real + b.imag * db.imag
                    bracket_count += int(derivative_lower <= 0 and derivative_upper >= 0)
                    lower = upper
                amplitude, frequency = namespace["newton_method"](
                    windowed, n, freq_estimate=seed, resolution=resolution)
                rows.append(dict(id=int(particle_id), axis=axis, samples=len(signal),
                                 input_finite=True, saved_nan=bool(np.isnan(saved)),
                                 replay_nan=bool(np.isnan(frequency)), brackets=bracket_count,
                                 initial_fft_size=round(1 / resolution), seed_frequency=seed,
                                 file=filename.name))
    frame = pd.DataFrame(rows)
    assert (frame.input_finite & frame.saved_nan & frame.replay_nan & frame.brackets.eq(0)).all()
    args.output.mkdir(parents=True, exist_ok=True)
    frame.to_csv(args.output / "nan-return-path.csv", index=False)
    summary = dict(status="PASS", signals=len(frame), all_inputs_finite=True,
                   all_saved_nan_reproduced=True, all_no_derivative_bracket=True,
                   library_sha256=hashes,
                   scope="Read-only diagnostic of saved calibration failures; no estimator or acceptance changes",
                   acceleration="Frozen function bodies, numba decorator omitted only")
    (args.output / "nan-return-path.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
