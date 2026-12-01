#!/usr/bin/env python3
"""Replot completed PR693 CSV estimates with the approximate published Figure 6 hull.
Usage: python scripts/plot_short_hulls.py DIRECTORY_WITH_CASE_CSVS
CSV layout: space-charge[-off]-tunes.csv in root and emittance-70/90.
No tracking or tune estimation is repeated. Hull data and provenance are in data/.
"""
from pathlib import Path
import sys,json,os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/pr693-matplotlib")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp/pr693-cache")
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent
hulls=pd.read_csv(HERE/'data/zhou-fig6-digitized-hulls.csv')
def make_plots(root,charged,control,q0,paper):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family':'DejaVu Serif','font.size':11,'axes.linewidth':.8,
                         'savefig.dpi':300,'pdf.fonttype':42,'ps.fonttype':42})
    fig,axes=plt.subplots(1,2,figsize=(11.2,4.5),constrained_layout=True)
    grid=np.linspace(-6,6,49)
    for frame,color,label in ((charged,'#2457a6','OPALX space charge'),):
        good=frame[frame.valid_x].copy()
        minima=[];slice_rows=[]
        for left,right in zip(grid[:-1],grid[1:]):
            values=good.loc[(good.s_initial_m>=left)&(good.s_initial_m<right),'Qx']
            minimum=values.min()
            minima.append(minimum)
            slice_rows.append(dict(emittance=epsilon,s_left_m=left,s_right_m=right,
                                   accepted_particles=len(values),Qx_min=minimum,
                                   max_depression_Qx=q0[0]-minimum))
        centres=(grid[:-1]+grid[1:])/2
        axes[0].plot(centres,minima,color=color,label='OPALX minimum accepted tune',lw=1.7)
        pd.DataFrame(slice_rows).to_csv(HERE/f'data/max-depression-slices-{epsilon}.csv',index=False)
    s=np.linspace(-6,6,501)
    axes[0].plot(s,3.233+(paper['Qx_theory']-3.233)*np.exp(-s*s/(2*1.5**2)),
                 '--',color='#b36b00',lw=1.4,label='Paper theory peak + Gaussian profile')
    axes[0].plot([0],[paper['Qx_PIC']],'o',color='#b22222',ms=6,label='Paper PIC core: {:.4f}'.format(paper['Qx_PIC']))
    axes[0].set(xlabel='Initial longitudinal position $s$ [m]',ylabel='Horizontal tune $Q_x$',
                title='Maximum depression: minimum tune by initial slice')
    axes[0].legend(fontsize=8.5,loc='best',frameon=False)
    good=charged[charged.valid_x&charged.valid_y]
    h=axes[1].hexbin(good.Qx,good.Qy,gridsize=100,mincnt=1,bins='log',cmap='viridis',rasterized=True)
    axes[1].plot(q0[0],q0[1],marker='o',ls='',mfc='none',mec='blue',mew=1.7,ms=9,
                 label='Bare tune',zorder=10)
    axes[1].set(xlabel='Horizontal tune $Q_x$',ylabel='Vertical tune $Q_y$',
                title='OPALX KV footprint')
    hull=hulls[hulls.emittance==epsilon].sort_values('vertex')
    xy=hull[['Qx','Qy']].to_numpy()
    xy=np.vstack([xy,xy[0]])
    axes[1].plot(xy[:,0],xy[:,1],color='#d0008f',ls='--',lw=1.4,
                 label='Paper hull (approx. digitized)',zorder=8)
    axes[1].legend(fontsize=8,frameon=False,loc='best')
    fig.colorbar(h,ax=axes[1],label='Particles per bin')
    axes[0].grid(alpha=.15,lw=.5)
    axes[1].grid(False)
    fig.suptitle('300 MeV KV benchmark: 131,072 macroparticles, 128 cells across the bunch',fontsize=12)
    fig.savefig(str(root/'kv-tune-comparison.png'))
    fig.savefig(str(root/'kv-tune-comparison.pdf'))
    plt.close(fig)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Plot maximum-depression slice profiles and particle footprints with approximate paper hulls.')
    parser.add_argument('--cases',type=Path,default=HERE/'cases')
    source=parser.parse_args().cases
    for epsilon in [50,70,90]:
        case=source/f'emittance-{epsilon}'
        charged=pd.read_csv(case/'space-charge-tunes.csv')
        control=pd.read_csv(case/'space-charge-off-tunes.csv')
        summary=json.loads((HERE/f'data/pr693-{epsilon}.json').read_text())
        out=HERE/'figures'/f'short-{epsilon}-hull'
        out.mkdir(exist_ok=True)
        make_plots(out,charged,control,[3.2331550664,2.8132163500],summary['paper'])
        for extension in ['pdf','png']:
            (out/f'kv-tune-comparison.{extension}').replace(HERE/'figures'/f'opalx-{epsilon}-footprint-hull.{extension}')
        out.rmdir()
