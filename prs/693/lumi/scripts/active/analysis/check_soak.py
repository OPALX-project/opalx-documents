#!/usr/bin/env python3
from read_timing import read_run_timing
import json,re,sys
from pathlib import Path
import numpy as np
root=Path(sys.argv[1]);run=root/'soak-2'
d=read_run_timing(run)
text=(run/'benchmark.stat').read_text();names=re.findall(r'&column\s+name=([^,]+),',text);rows=[]
for line in text.splitlines():
    try:v=list(map(float,line.split()))
    except ValueError:continue
    if len(v)==len(names):rows.append(v)
a=np.array(rows);assert np.isfinite(a).all();assert (a[:,names.index('numParticles')]==131072).all()
log=(run/'run.log').read_text();m=re.search(r'TIntegration1\.+\s+n=\s*(\d+)',log);assert m and int(m[1])==7000
print(json.dumps(dict(passed=True,steps=7000,ranks=2,particles=131072,opal_wall_s=d['main_wall_s']),indent=2))
