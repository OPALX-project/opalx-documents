#!/usr/bin/env python3
"""Reconcile saved candidate R43 with Eremey's reference-aligned COSY value.

The common physical output point is retained; only the section orientation and
slope normalization change. For the midplane vertical linear block, the event
plane tilt introduces no first-order arrival-path correction, and y' acquires
cos(reference angle). This does not rerun COSY or establish full-map agreement.
"""
import json
from pathlib import Path

import numpy as np

P = Path(__file__).resolve().parent
entry = json.loads((P/'full_maps.json').read_text())['0.2']
w = np.array(entry['reference'])
normal = np.array(entry['normal'])
direction = w[3:6]/np.linalg.norm(w[3:6])
cosine = float(direction @ normal)
r43 = float(np.array(entry['slopes'])[3, 2])
cosy = .037926812012819
result = dict(source_comment='https://github.com/OPALX-project/OPALX/issues/551#issuecomment-7289756288',
              candidate_nominal_frame_R43=r43, frame_cosine=cosine,
              candidate_reference_aligned_R43=r43*cosine,
              eremey_reported_COSY_FR2p5_R43=cosy,
              difference=r43*cosine-cosy,
              scope='On-momentum vertical R43 only; archived candidate, reported COSY result')
assert abs(result['difference']) < 1e-12
(P/'eremey_comparison.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
