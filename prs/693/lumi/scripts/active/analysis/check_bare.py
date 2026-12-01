#!/usr/bin/env python3
import json,sys
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);rows=[]
expected=np.array([3.233155066402774,2.8132163500345055])
for ranks in (1,2):
    d=json.loads((root/('bare-'+str(ranks))/'orbit.json').read_text())
    q=np.array([d['full_tunes']['horizontal'],d['full_tunes']['vertical']])
    assert np.max(abs(q-expected))<1e-7
    assert max(abs(x) for x in d['residual'])<1e-10
    rows.append(dict(ranks=ranks,Qx=float(q[0]),Qy=float(q[1]),expected=expected.tolist()))
print(json.dumps(dict(passed=True,results=rows),indent=2))
