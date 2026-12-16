#!/usr/bin/env python3
"""Compare shared output times in PR705 and the earlier one-GPU baseline."""
import argparse
import hashlib
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd


def load(path):
    text = path.read_text()
    columns = re.findall(r'&column\s+name=([^,]+),', text)
    rows = []
    for line in text.splitlines():
        try:
            values = list(map(float, line.split()))
        except ValueError:
            continue
        if len(values) == len(columns):
            rows.append(values)
    frame = pd.DataFrame(rows, columns=columns)
    assert len(frame) > 0 and np.isfinite(frame.to_numpy()).all()
    assert frame.t.is_unique and frame.t.is_monotonic_increasing
    return frame


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('current', type=Path)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    current, baseline = load(args.current), load(args.baseline)
    assert list(current.columns) == list(baseline.columns)
    paired = current.merge(baseline, on='t', suffixes=('_new', '_old'), validate='one_to_one')
    assert len(paired) == len(current), 'Output times must match exactly'
    assert (paired.numParticles_new == 131072).all()
    assert (paired.numParticles_old == 131072).all()
    comparisons = []
    for name in current.columns.drop('t'):
        old, new = paired[name + '_old'], paired[name + '_new']
        difference = float(abs(new - old).max())
        scale = float(abs(old).max())
        comparisons.append(dict(column=name, max_abs_difference=difference,
                                baseline_column_scale=scale,
                                max_difference_over_column_scale=difference/scale if scale else None))
    comparisons.sort(key=lambda r: r['max_difference_over_column_scale'] or 0, reverse=True)
    result = dict(scope='Shared SDDS output times; reports differences without changing any numerical tolerance',
                  rows=len(paired), first_t_ns=float(paired.t.iloc[0]),
                  last_t_ns=float(paired.t.iloc[-1]), particles=131072,
                  sources={str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in [args.current, args.baseline]}, comparisons=comparisons)
    args.out.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'comparisons'}))
    print(pd.DataFrame(comparisons).head(8).to_string(index=False))


if __name__ == '__main__':
    main()
