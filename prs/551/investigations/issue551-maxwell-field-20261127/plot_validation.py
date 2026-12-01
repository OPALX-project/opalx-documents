#!/usr/bin/env python3
"""Publication-quality figures from the standalone validation results."""
import os
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR', '/tmp/opalx-551-maxwell-matplotlib')
os.environ.setdefault('XDG_CACHE_HOME', '/tmp/opalx-551-font-cache')
Path(os.environ['XDG_CACHE_HOME']).mkdir(parents=True, exist_ok=True)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from field_model import profile

P = Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':9,
                     'axes.labelsize':9, 'axes.titlesize':10,
                     'legend.fontsize':7.5, 'xtick.labelsize':8, 'ytick.labelsize':8,
                     'axes.spines.top':False, 'axes.spines.right':False,
                     'savefig.dpi':240, 'svg.fonttype':'none', 'pdf.fonttype':42})
fig, axes = plt.subplots(1,2, figsize=(7.2,3.25), layout='constrained')
u = np.linspace(-1.6,1.2,900)
for y, color in zip([0.,.25,.4,.49], ['#111111','#0072B2','#009E73','#D55E00']):
    by = [profile(complex(d,y),1.)[0].real for d in u]
    axes[0].plot(u,by,label=rf'$y/g={y:g}$',color=color,lw=1.4)
axes[0].set(xlabel=r'Outward normal distance $d/g$', ylabel=r'$B_y/B_0$',
            title='(a) Exact single-fringe continuation')
axes[0].legend(frameon=False, loc='upper right')
axes[0].axhline(0,color='.8',lw=.6,zorder=-1)
df=pd.read_csv(P/'nonlinear_comparison.csv')
labels = [('bundle_perp','Bundle truncation','#D55E00'),
          ('potential_N1',r'Potential $N=1$','#0072B2'),
          ('potential_N2',r'Potential $N=2$','#009E73'),
          ('potential_N3',r'Potential $N=3$','#CC79A7'),
          ('potential_N4',r'Potential $N=4$','#333333')]
for name,label,color in labels:
    z=df[df.approximation==name]
    axes[1].loglog(z.initial_y_over_g,np.maximum(abs(z.y_error),1e-16),
                   '-o',ms=3,lw=1.1,color=color,label=label)
axes[1].set(xlabel=r'Initial vertical offset $y_{\mathrm{in}}/g$',
            ylabel=r'Final position error $|\Delta y_{\mathrm{out}}|$ [m]',
            title='(b) Tracking error relative to exact field')
axes[1].set_ylim(1e-16,2e-3)
axes[1].legend(frameon=False,loc='upper left')
axes[1].grid(True,which='major',color='.9',lw=.5)
for ext in ['png','pdf','svg']:
    fig.savefig(P/f'validation_figure.{ext}')
print(P/'validation_figure.png')
