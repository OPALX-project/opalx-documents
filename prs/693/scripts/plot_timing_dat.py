#!/usr/bin/env python3
"""Standalone histogram/profile of every native timing.dat Wall max value.

Each observation is a named aggregate timer, not a per-step measurement.
The regex accepts one padding dot as well as longer dotted padding.
"""
from pathlib import Path
import argparse,hashlib,json,math,re,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/pr693-timing-mpl')
os.environ.setdefault('XDG_CACHE_HOME','/tmp/pr693-timing-cache')
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.ticker import MaxNLocator

R=Path(__file__).resolve().parents[1]


def read_all(path):
    timers={}
    for line in path.read_text().splitlines():
        m=re.match(r'^\s*(.*?)\.+\s+(\d+)\s+(.+)$',line)
        if not m:continue
        values=[float(x)for x in m[3].split()]
        if len(values)!=3:continue
        name=m[1].strip();assert name not in timers,name
        maximum,minimum,average=values
        assert all(math.isfinite(v)and v>=0 for v in values)
        assert minimum<=average<=maximum
        timers[name]=dict(wall_max_s=maximum,wall_min_s=minimum,wall_avg_s=average,ranks=int(m[2]))
    assert 'mainTimer'in timers and 'External field eval'in timers
    # Cross-check row coverage independently of the padding-dot regex.
    numeric_rows=0
    for line in path.read_text().splitlines():
        fields=line.split()
        if len(fields)<5:continue
        try:
            int(fields[-4]);list(map(float,fields[-3:]));numeric_rows+=1
        except ValueError:pass
    assert len(timers)==numeric_rows,(len(timers),numeric_rows)
    return timers


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timing-root',type=Path,default=R/'data/full10-20261128')
    parser.add_argument('--out-dir',type=Path,default=R/'figures/timing')
    args=parser.parse_args();args.out_dir.mkdir(parents=True,exist_ok=True)
    rows=[];sources=[]
    for e in [50,70,90]:
        for mode in ['rf','no-rf']:
            folder=args.timing_root/mode/('emittance-%s'%e)
            path=folder/'native-timing.dat';case=json.loads((folder/'native-case.json').read_text())
            turns=case['max_steps']*case['dt_s']/case['reference_period_s']
            for timer,values in read_all(path).items():
                rows.append(dict(emittance=e,mode=mode,timer=timer,nominal_turns=turns,
                    wall_max_s_per_turn=values['wall_max_s']/turns,**values))
            sources.append(dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    frame=pd.DataFrame(rows);frame.to_csv(args.out_dir/'timing-values.csv',index=False)
    plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'pdf.fonttype':42,'savefig.dpi':300})
    positive=frame.loc[frame.wall_max_s>0,'wall_max_s']
    edges=np.logspace(math.floor(np.log10(positive.min())),math.ceil(np.log10(positive.max())),25)
    hist,axes=plt.subplots(1,3,figsize=(11.5,4.5));hist.subplots_adjust(left=.07,right=.98,bottom=.26,top=.81,wspace=.27)
    for e,ax in zip([50,70,90],axes):
        zeros=[]
        for mode,color,style,label in [('no-rf','#666666','--','No RF'),('rf','#2457a6','-','RF + spread')]:
            values=frame.loc[(frame.emittance==e)&(frame['mode']==mode),'wall_max_s']
            ax.hist(values[values>0],bins=edges,histtype='step',lw=1.7,color=color,linestyle=style,label=label)
            zeros.append('%s: %s zero'%(label,int((values==0).sum())))
        ax.set_xscale('log');ax.set(xlabel='Reported aggregate Wall max [s]',ylabel='Number of named timers',title=r'%s $\pi$ mm mrad'%e)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True));ax.legend(frameon=False,fontsize=8)
        ax.text(.02,-.24,'; '.join(zeros),transform=ax.transAxes,fontsize=7.5)
    hist.suptitle('Distribution of native timing.dat timer values',y=.96,fontsize=14)
    hist.text(.5,.035,'One observation per named timer. Zero values are excluded from the logarithmic axis.\nTimers are inclusive/nested; this is not a distribution of per-step or per-turn samples.',ha='center',fontsize=9)
    hist.savefig(args.out_dir/'timing-histogram.png')
    profile,axes=plt.subplots(3,1,figsize=(10.5,10));profile.subplots_adjust(left=.22,right=.98,bottom=.10,top=.92,hspace=.47)
    for e,ax in zip([50,70,90],axes):
        rf=frame.loc[(frame.emittance==e)&(frame['mode']=='rf')].set_index('timer')
        off=frame.loc[(frame.emittance==e)&(frame['mode']=='no-rf')].set_index('timer')
        names=rf.drop(index='mainTimer').nlargest(8,'wall_max_s').index.tolist()[::-1];y=np.arange(len(names))
        ax.barh(y-.18,off.loc[names,'wall_max_s_per_turn'],height=.34,color='#999999',label='No RF')
        ax.barh(y+.18,rf.loc[names,'wall_max_s_per_turn'],height=.34,color='#2457a6',label='RF + spread')
        ax.set(yticks=y,yticklabels=names,xlabel='Reported Wall max / nominal tracked turn [s]',title=r'%s $\pi$ mm mrad'%e)
        ax.legend(frameon=False,fontsize=8,loc='lower right')
    profile.suptitle('Largest reported component timers',y=.975,fontsize=14)
    profile.text(.5,.025,'Top eight components by RF Wall max; mainTimer excluded. Bars are inclusive/nested and are not additive.\nBoth configurations use the same executable and allocation. RF also adds energy spread and two RF probes.',ha='center',fontsize=9)
    profile.savefig(args.out_dir/'timing-profile.png')
    with PdfPages(args.out_dir/'timing-histogram.pdf')as pdf:
        pdf.savefig(hist);pdf.savefig(profile)
    plt.close(hist);plt.close(profile)
    (args.out_dir/'timing-provenance.json').write_text(json.dumps(dict(
        scope='Standalone timing analysis; excluded from the Beamer presentation',
        method='Every3-columnWallmax/min/avgrow; onepaddingdotallowed; mainTimerWalltotrownotdouble-counted; distributionofnamedaggregateWallmaxvalues',
        zero_handling='Counted in annotations, omitted fromlogarithmic histogram axis',
        observations=len(frame),sources=sources),indent=2)+'\n')
    print('Wrote separate two-page timing histogram/profile from %s named aggregate timers.'%len(frame))


if __name__=='__main__':main()
