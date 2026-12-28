#!/usr/bin/env python3
"""Publication-quality numerical scope and map-comparison figure."""
import os
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR','/tmp/opalx551-scope-mpl')
os.environ.setdefault('XDG_CACHE_HOME','/tmp/opalx551-scope-fonts')
Path(os.environ['XDG_CACHE_HOME']).mkdir(parents=True,exist_ok=True)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

P=Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,
                     'axes.titlesize':10,'legend.fontsize':8,'xtick.labelsize':8,
                     'ytick.labelsize':8,'axes.spines.top':False,'axes.spines.right':False,
                     'pdf.fonttype':42,'svg.fonttype':'none','savefig.dpi':240})
fig,axes=plt.subplots(1,2,figsize=(7.2,3.25),layout='constrained')
a=pd.read_csv(P/'aperture-scan.csv')
axes[0].semilogy(a.vertical_fraction,a.peak_single_face_field,'-o',ms=3,
                 color='#0072B2',label=r'Peak $|f|$')
axes[0].semilogy(a.vertical_fraction,a.peak_g_derivative,'-s',ms=3,
                 color='#D55E00',label=r'Peak $g|f^\prime|$')
axes[0].axvline(.45,color='#009E73',ls='--',lw=1.2,label='Provisional domain')
axes[0].axvline(.5,color='.35',ls=':',lw=1.2,label='Physical half-gap')
axes[0].set(xlim=(.2,.523),ylim=(.8,2500),xlabel=r'Vertical offset $|y|/g$',
            ylabel='Dimensionless magnitude',title='(a) Growth toward the analytic pole')
axes[0].legend(frameon=False,loc='upper left')
axes[0].grid(which='major',color='.9',lw=.5)
m=pd.read_csv(P/'support-maps.csv');m=m[m['mode']=='vector'].sort_values('g')
axes[1].loglog(m.g,m.maximum_map_difference,'-o',color='#0072B2',ms=4,
               label='Support minus exact')
axes[1].loglog(m.g,m.step_refinement_difference,'-s',color='#009E73',ms=4,
               label='Step-refinement difference')
axes[1].axhline(1e-9,color='#D55E00',ls='--',lw=1.2,label='Study acceptance budget')
axes[1].set(xlabel='Full gap g [m]',ylabel='Maximum scaled map-entry difference',
            title='(b) Vector-potential support check',ylim=(1e-15,4e-9))
axes[1].legend(frameon=False,loc='upper right')
axes[1].grid(which='major',color='.9',lw=.5)
for extension in ['png','pdf','svg']:
    fig.savefig(P/f'scope-figure.{extension}')
print(P/'scope-figure.png')
