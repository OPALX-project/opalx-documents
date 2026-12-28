#!/usr/bin/env python3
"""Smooth-profile longitudinal field comparison; no OPALX/PyFFA tracking."""
import os
os.environ.setdefault('MPLCONFIGDIR','/tmp/csns-longitudinal-model-mpl')
os.environ.setdefault('XDG_CACHE_HOME','/tmp/csns-longitudinal-model-cache')
from pathlib import Path
import hashlib
import json
import math
import numpy as np
import pandas as pd
from scipy.constants import epsilon_0, elementary_charge
from scipy.integrate import quad
from scipy.special import ndtr
from scipy.signal import convolve
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
CASE=ROOT.parent/'data/full10-20261128/rf/emittance-90/native-case.json'
case=json.loads(CASE.read_text())
Q=case['physical_protons']*elementary_charge
SIGMA=case['longitudinal_sigma_m']
CUT=case['longitudinal_cut_sigma']*SIGMA
NORMAL=ndtr(CUT/SIGMA)-ndtr(-CUT/SIGMA)
GAMMA=1+case['energy_MeV']/938.2720813
A=.04
CIRCUMFERENCE=case['reference_length_m']
G=6.36


def density(s):
    s=np.asarray(s)
    return Q/(np.sqrt(2*np.pi)*SIGMA*NORMAL)*np.exp(-.5*(s/SIGMA)**2)*(abs(s)<=CUT)


def kernel(u,gamma=1.):
    # On-axis field of a uniform charged disk. Stable far-field evaluation.
    v=gamma*np.asarray(u)
    r=np.sqrt(A*A+v*v)
    return np.sign(v)/(2*np.pi*epsilon_0*r*(r+abs(v)))


def primitive(u,gamma=1.):
    v=gamma*np.asarray(u)
    return -1/(2*np.pi*epsilon_0*gamma*(np.sqrt(A*A+v*v)+abs(v)))


def exact(s,gamma=1.):
    if s==0:return 0.
    if s<0:return -exact(-s,gamma)
    # Pair positive and negative source separations to avoid cancellation.
    boundaries=sorted(set([0.,A/gamma, .25,1.,abs(CUT-s),CUT+s]))
    boundaries=[x for x in boundaries if 0<=x<=CUT+s]
    def integrand(u):return float(kernel(u,gamma)*(density(s-u)-density(s+u)))
    return sum(quad(integrand,lo,hi,epsabs=2e-6,epsrel=2e-10,limit=150)[0]
               for lo,hi in zip(boundaries[:-1],boundaries[1:]))


def discrete(n,method):
    ds=CIRCUMFERENCE/n
    s=(np.arange(n)-(n-1)/2)*ds
    hi=np.clip(s+ds/2,-CUT,CUT)/SIGMA
    lo=np.clip(s-ds/2,-CUT,CUT)/SIGMA
    lam=Q*(ndtr(hi)-ndtr(lo))/(NORMAL*ds)
    assert abs(float(lam.sum()*ds)/Q-1)<1e-12
    delta=np.arange(-n+1,n)*ds
    if method=='point_disks':
        weights=ds*kernel(delta)
    elif method=='uniform_cells':
        weights=primitive(delta+ds/2)-primitive(delta-ds/2)
    elif method=='linear_hats':
        x,w=np.polynomial.legendre.leggauss(64)
        weights=np.zeros(len(delta))
        for lower,upper in [(-ds,0.),(0.,ds)]:
            u=(lower+upper)/2+(upper-lower)/2*x
            h=1-abs(u)/ds
            weights+=kernel(delta[:,None]-u)@(h*w*(upper-lower)/2)
    else:raise ValueError(method)
    weights[n-1]=0.
    assert np.max(abs(weights+weights[::-1]))<1e-12*max(abs(weights))
    es=convolve(lam,weights,mode='full',method='direct')[n-1:n-1+n]
    assert abs(float(np.dot(lam,es)))/max(1,float(np.dot(abs(lam),abs(es))))<1e-12
    return s,es,ds


def main():
    coordinates=np.linspace(-4.5,4.5,241)
    zhou=np.array([exact(s) for s in coordinates])
    moving=np.array([exact(s,GAMMA) for s in coordinates])
    opal=G/(4*np.pi*epsilon_0*GAMMA**2)*coordinates/SIGMA**2*density(coordinates)
    profiles=pd.DataFrame(dict(s_m=coordinates,lambda_C_per_m=density(coordinates),
                                opal_g_model_V_per_m=opal,zhou_continuous_disk_V_per_m=zhou,
                                moving_disk_reference_V_per_m=moving))
    profiles.to_csv(ROOT/'continuous-profiles.csv',index=False)
    rows=[]
    cached={}
    for n in [763,1526,3052]:
        ds=CIRCUMFERENCE/n
        s=(np.arange(n)-(n-1)/2)*ds
        mask=abs(s)<=3*SIGMA
        reference=np.array([exact(float(z)) for z in s[mask]])
        for method in ['point_disks','uniform_cells','linear_hats']:
            _,field,_=discrete(n,method)
            relative=float(np.linalg.norm(field[mask]-reference)/np.linalg.norm(reference))
            cached[n,method]=(s,field)
            rows.append(dict(slices=n,ds_m=ds,ds_over_a=ds/A,method=method,
                             relative_L2_error_3sigma=relative))
    table=pd.DataFrame(rows)
    table.to_csv(ROOT/'discretization.csv',index=False)
    points=[]
    for s in [.75,1.5,3.,4.5]:
        op=float(G/(4*np.pi*epsilon_0*GAMMA**2)*s/SIGMA**2*density(s))
        zh=exact(s); mv=exact(s,GAMMA)
        points.append(dict(s_m=s,opal_g_V_per_m=op,zhou_disk_V_per_m=zh,
                           moving_disk_V_per_m=mv,zhou_over_opal=zh/op,moving_over_opal=mv/op))
    pd.DataFrame(points).to_csv(ROOT/'field-values.csv',index=False)
    plt.rcParams.update({'font.family':'serif','font.serif':['STIXGeneral'],
                         'mathtext.fontset':'stix','font.size':9,'axes.labelsize':10,
                         'pdf.fonttype':42,'savefig.dpi':300})
    fig,ax=plt.subplots(1,2,figsize=(8.0,3.5),layout='constrained')
    ax[0].plot(coordinates,opal/1000,color='#005a9c',lw=1.6,label=r'OPALX: $g=6.36$, $\gamma^{-2}$')
    ax[0].plot(coordinates,zhou/1000,color='#a5137f',lw=1.6,label='Zhou: continuous disk model')
    ax[0].plot(coordinates,moving/1000,color='#b96610',lw=1.3,ls='--',label='Rigidly moving disk reference')
    for a in ax:
        a.set(xlabel=r'Bunch coordinate $s$ [m]',ylabel=r'$E_s$ [kV/m]',xlim=(-4.5,4.5))
        a.axhline(0,color='.7',lw=.5)
        a.tick_params(direction='in',top=True,right=True)
    ax[0].legend(fontsize=8,frameon=False,loc='upper left',
                 title='300 MeV; '+r'$a=40$ mm, $\sigma_s=1.5$ m',title_fontsize=8)
    ax[1].plot(coordinates,zhou/1000,color='#a5137f',lw=1.6,label='Continuous disk model')
    for method,label,color,style in [('point_disks','Point disks','#587282',':'),
                                      ('uniform_cells','Integrated uniform cells','#b96610','--'),
                                      ('linear_hats','Integrated linear source','#1c7a52','-.')]:
        s,field=cached[763,method]
        ax[1].plot(s,field/1000,color=color,ls=style,lw=1.2,label=label)
    ax[1].legend(fontsize=8,frameon=False,loc='upper left',
                 title=r'$\Delta s=93.75$ mm (763 ring cells)',title_fontsize=8)
    for ext in ['png','pdf']:fig.savefig(ROOT/('longitudinal-models.'+ext),facecolor='white')
    plt.close(fig)
    metadata=dict(scope='Independent smooth truncated Gaussian profile, no PIC sampling, geometry evolution, native tracking or tune prediction',
                  case_source=str(CASE),case_sha256=hashlib.sha256(CASE.read_bytes()).hexdigest(),
                  Q_C=Q,sigma_s_m=SIGMA,cut_m=CUT,gamma=GAMMA,g=G,a_m=A,
                  circumference_m=CIRCUMFERENCE,source_reconstruction='Exact Gaussian charge per cell for all discrete methods; linear hats use the cell mean values as nodal coefficients',
                  moving_reference='Replace longitudinal disk-kernel separation by gamma*s; no additional gamma multiplier',
                  particle_frame_note='Nominal gamma(300MeV), not OPALX container mean-momentum gamma; this is a continuum model comparison, not a regression of a native snapshot.',
                  field_values=points,discretization=rows)
    (ROOT/'numeric-summary.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(pd.DataFrame(points).to_string(index=False))
    print(table.to_string(index=False))


if __name__=='__main__':main()
