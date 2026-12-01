#!/usr/bin/env python3
"""End-to-end known-tone check through synthetic laboratory PROBE HDF5 files."""
import json
from pathlib import Path
import sys
import math
import h5py
import numpy as np
from tune_analysis import reference_functions,load_stations,analyze_records

root=Path(sys.argv[1])
root.mkdir(parents=True,exist_ok=False)
functions,p0,orbit=reference_functions()
qx=np.array([2.3,2.7417,2.999,3.001,3.233155,3.8])
qy=np.array([2.813,2.45,2.999,3.001,3.2,2.65])
samples=512
records={key:[] for key in ('id','time','x','y','z','px','py','pz','station')}
bx,ax,by,ay=[float(functions[i](0)) for i in (2,3,4,5)]
r0,u0=[float(functions[i](0)) for i in (0,1)]
for particle in range(len(qx)):
    for sample in range(samples):
        station=sample%8
        angle=station*math.pi/4
        a=.008*math.cos(2*math.pi*qx[particle]*sample/8+.17*particle)
        u=(-.008*math.sin(2*math.pi*qx[particle]*sample/8+.17*particle)-ax*a)/bx
        y=.006*math.cos(2*math.pi*qy[particle]*sample/8+.31*particle)
        w=(-.006*math.sin(2*math.pi*qy[particle]*sample/8+.31*particle)-ay*y)/by
        r=r0+a;ur=u0+u;ut=math.sqrt(1-ur*ur-w*w)
        row=dict(id=particle,time=sample*orbit['circumference_m']/(299792458*p0/math.sqrt(1+p0*p0))/8,
                 x=-12+r*math.cos(angle),y=y,z=r*math.sin(angle),
                 px=p0*(ur*math.cos(angle)-ut*math.sin(angle)),py=p0*w,
                 pz=p0*(ur*math.sin(angle)+ut*math.cos(angle)),station=station)
        for key in records:records[key].append(row[key])
records={k:np.array(v) for k,v in records.items()}
for station in range(8):
    with h5py.File(str(root/('station-{}.h5'.format(station))),'w') as f:
        group=f.create_group('Step#0')
        mask=records['station']==station
        for key in records:
            if key!='station':group[key]=records[key][mask][::-1]
raw,counts=load_stations(root)
out=analyze_records(raw,functions,p0,480,batch=4)
error_x=float(max(abs(out['Qx']-qx)))
error_y=float(max(abs(out['Qy']-qy)))
assert error_x<1e-5 and error_y<1e-5
assert out['valid_x'].all() and out['valid_y'].all()
assert out['complete_station_sequence'].all()
report=dict(passed=True,max_horizontal_error=error_x,max_vertical_error=error_y,
            station_counts=counts,known_Qx=qx.tolist(),estimated_Qx=out['Qx'].tolist(),
            known_Qy=qy.tolist(),estimated_Qy=out['Qy'].tolist())
(root/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
