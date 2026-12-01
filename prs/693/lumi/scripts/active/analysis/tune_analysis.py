#!/usr/bin/env python3
"""Independent frequency extraction from passive eight-station particle data.

Peak selection uses no paper tune or expected tune window. Positive canonical
oscillator orientation gives a negative complex frequency; eight stations resolve
full tunes between zero and four. A phase-winding estimate checks that branch.
"""
import math
from pathlib import Path
import h5py
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from reference import Model, PERIOD
from reproduce import MASS, SPIRAL

FIELDS=np.dtype([('id','i8'),('station','u1'),('time','f8'),('r','f8'),
                 ('u','f8'),('y','f8'),('w','f8'),('p','f8')])


def frequency(signal):
    """Return full tune, coherence, and independent oriented phase-slope tune."""
    signal=np.atleast_2d(np.asarray(signal,dtype=np.complex128))
    count=signal.shape[1]
    if count<16: raise ValueError('At least 16 spatial samples required')
    time=np.arange(count,dtype=float)-(count-1)/2.
    centered=signal-signal.mean(axis=1,keepdims=True)
    window=np.sin(np.pi*np.arange(count)/(count-1))**4
    weighted=centered*window
    nfft=8*count
    spectrum=np.abs(np.fft.fft(weighted,n=nfft,axis=1))
    spectrum[:,0]=0.
    index=np.argmax(spectrum,axis=1)
    initial=np.fft.fftfreq(nfft)[index]
    estimate=initial.copy()
    width=1./nfft
    derivative=-2j*np.pi*time
    for _ in range(7):
        phase=np.exp(-2j*np.pi*estimate[:,None]*time)
        terms=weighted*phase
        value=terms.sum(axis=1)
        first=(terms*derivative).sum(axis=1)
        second=(terms*derivative**2).sum(axis=1)
        gradient=2*np.real(first*np.conj(value))
        hessian=2*np.real(second*np.conj(value)+first*np.conj(first))
        step=np.divide(gradient,hessian,out=np.zeros_like(gradient),where=hessian<0)
        estimate=np.clip(estimate-np.clip(step,-width/2,width/2),initial-width,initial+width)
    value=np.sum(weighted*np.exp(-2j*np.pi*estimate[:,None]*time),axis=1)
    denominator=np.sum(np.abs(weighted),axis=1)
    coherence=np.divide(abs(value),denominator,out=np.zeros_like(denominator),where=denominator>0)
    angles=np.unwrap(np.angle(centered),axis=1)
    phase_tune=-8*np.sum(angles*time,axis=1)/(2*np.pi*np.sum(time*time))
    return -8*estimate,coherence,phase_tune


def reference_functions():
    model=Model(300.)
    orbit=model.solve()
    initial=np.r_[orbit['radius_m'],orbit['pr_over_p'],np.eye(2).ravel(),np.eye(2).ravel(),0.]
    sol=solve_ivp(model.rhs,(0,PERIOD),initial,method='DOP853',rtol=2e-12,
                  atol=2e-13,max_step=.0005,dense_output=True)
    grid=np.linspace(0,PERIOD,8193)
    values=sol.sol(grid)
    functions=[]
    for vector in values[:2]:
        vector=vector.copy();vector[-1]=vector[0]
        functions.append(CubicSpline(grid,vector,bc_type='periodic'))
    for offset in (2,6):
        cell=sol.y[offset:offset+4,-1].reshape(2,2)
        phase=math.acos(np.trace(cell)/2)
        beta=cell[0,1]/math.sin(phase)
        alpha=(cell[0,0]-cell[1,1])/(2*math.sin(phase))
        covariance=np.array([[beta,-alpha],[-alpha,(1+alpha*alpha)/beta]])
        matrices=values[offset:offset+4].T.reshape(-1,2,2)
        transported=matrices@covariance@matrices.transpose(0,2,1)
        for vector in (transported[:,0,0],-transported[:,0,1]):
            vector=vector.copy();vector[-1]=vector[0]
            functions.append(CubicSpline(grid,vector,bc_type='periodic'))
    p0=math.sqrt(.3*(.3+2*MASS))/MASS
    return functions,p0,orbit


def signals(block,functions,p0,energy_correction=True):
    if energy_correction:
        scale=(block['p']/p0)**(1/(7.630003+1))
        phase=(-math.tan(SPIRAL)*np.log(scale))%PERIOD
    else:
        scale=np.ones(block.shape)
        phase=np.zeros(block.shape)
    r0=scale*functions[0](phase)
    u0=functions[1](phase)
    bx=scale*functions[2](phase);ax=functions[3](phase)
    by=scale*functions[4](phase);ay=functions[5](phase)
    x=block['r']-r0
    u=block['u']-u0
    y=block['y'];w=block['w']
    horizontal=(x+1j*(ax*x+bx*u))/np.sqrt(bx)
    vertical=(y+1j*(ay*y+by*w))/np.sqrt(by)
    return horizontal,vertical


def load_stations(run):
    """Read only the fields needed for optics; each HDF5 block is kept small."""
    run=Path(run)
    files=[run/('station-{}.h5'.format(i)) for i in range(8)]
    counts=[]
    for path in files:
        with h5py.File(str(path),'r') as f:
            counts.append(sum(len(g['id']) for g in f.values()))
    result=np.empty(sum(counts),dtype=FIELDS)
    cursor=0
    for station,path in enumerate(files):
        angle=station*math.pi/4
        c,s=math.cos(angle),math.sin(angle)
        with h5py.File(str(path),'r') as f:
            for group in f.values():
                n=len(group['id']);end=cursor+n
                x=group['x'][:]+12.;z=group['z'][:]
                px=group['px'][:];py=group['py'][:];pz=group['pz'][:]
                p=np.sqrt(px*px+py*py+pz*pz)
                assert np.isfinite(p).all() and (p>0).all()
                assert np.max(abs(-x*s+z*c))<1e-8
                assert ((-px*s+pz*c)>0).all()
                result['id'][cursor:end]=group['id'][:]
                result['station'][cursor:end]=station
                result['time'][cursor:end]=group['time'][:]
                result['r'][cursor:end]=x*c+z*s
                result['u'][cursor:end]=(px*c+pz*s)/p
                result['y'][cursor:end]=group['y'][:]
                result['w'][cursor:end]=py/p
                result['p'][cursor:end]=p
                cursor=end
        print('Read station {}: {} crossings'.format(station,counts[station]),flush=True)
    for name in FIELDS.names:
        assert np.isfinite(result[name]).all()
    order=np.lexsort((result['time'],result['id']))
    result=result[order]
    del order
    return result,counts


def analyze_records(records,functions,p0,length,skip=16,batch=512):
    ids,starts,counts=np.unique(records['id'],return_index=True,return_counts=True)
    same=records['id'][1:]==records['id'][:-1]
    station_step=(records['station'][1:].astype(np.int16)-records['station'][:-1])%8
    wrong=same & ((station_step!=1)|(np.diff(records['time'])<=0))
    bad_ids=np.unique(records['id'][1:][wrong])
    valid=(counts>=skip+length)&~np.isin(ids,bad_ids)
    out={name:np.full(len(ids),np.nan) for name in
         ('Qx','Qy','coherence_x','coherence_y','phase_Qx','phase_Qy',
          'early_Qx','early_Qy','late_Qx','late_Qy','fixed_Qx','fixed_Qy')}
    selected=np.flatnonzero(valid)
    for first in range(0,len(selected),batch):
        locations=selected[first:first+batch]
        indices=starts[locations,None]+skip+np.arange(length)
        block=records[indices]
        qx,qy=signals(block,functions,p0)
        for axis,signal in (('x',qx),('y',qy)):
            tune,coherence,phase=frequency(signal)
            out['Q'+axis][locations]=tune
            out['coherence_'+axis][locations]=coherence
            out['phase_Q'+axis][locations]=phase
            out['early_Q'+axis][locations]=frequency(signal[:,:length//2])[0]
            out['late_Q'+axis][locations]=frequency(signal[:,length//2:])[0]
        fixed_x,fixed_y=signals(block,functions,p0,False)
        out['fixed_Qx'][locations]=frequency(fixed_x)[0]
        out['fixed_Qy'][locations]=frequency(fixed_y)[0]
        if first%8192==0:print('Analyzed {} / {} particles'.format(first,len(selected)),flush=True)
    out.update(id=ids,n_crossings=counts,complete_station_sequence=~np.isin(ids,bad_ids),
               enough_samples=counts>=skip+length)
    for axis in ('x','y'):
        q=out['Q'+axis]
        out['valid_'+axis]=(valid & np.isfinite(q) & (q>16./length)&(q<4-16./length)
                             &(out['coherence_'+axis]>.35)
                             &(abs(q-out['phase_Q'+axis])<.05))
    return out
