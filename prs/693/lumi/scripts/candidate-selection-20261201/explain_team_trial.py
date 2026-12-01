"""Plot verified resources from the rejected team experiment, not a new run."""
from pathlib import Path
import os,json
os.environ.setdefault('MPLCONFIGDIR','/tmp/prab-candidate-explain-mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
p=Path(__file__).resolve().parent
f=pd.read_csv(p/'evidence/analysis/kernel-comparison.csv')
f=f[f.label.eq('Candidate scan')].set_index('which').loc[['baseline','candidate']]
f[['duration_us','OccupancyPercent','traffic_MiB','VGPR','scratch_bytes','workgroup','grid']].to_csv(p/'team-resource-comparison.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42})
fig,axes=plt.subplots(1,4,figsize=(11,3.8))
for ax,col,title,fmt in zip(axes,['duration_us','OccupancyPercent','scratch_bytes','traffic_MiB'],['Counter-sample duration (µs)','Sample occupancy (%)','Private bytes / thread','Reported traffic (MiB)'],['.1f','.1f','.0f','.1f']):
 vals=f[col].to_numpy();ax.bar([0,1],vals,color=['#7B8FAD','#C47736']);ax.set_xticks([0,1],['Particle-wise','Team OR'],rotation=15);ax.set_title(title,fontsize=10);ax.set_ylim(0,max(vals)*1.23)
 for i,v in enumerate(vals):ax.text(i,v+max(vals)*.035,format(v,fmt),ha='center',fontsize=10)
 ax.spines[['top','right']].set_visible(False)
fig.suptitle('Rejected team experiment: higher occupancy did not improve the scan',fontsize=14,weight='bold')
fig.text(.03,.025,'Selected dispatches 5–10 can precede warmup; counter replay changes execution. Traffic counts external-memory requests, not resident VRAM.',fontsize=9)
fig.tight_layout(rect=(0,.09,1,.9))
for ext in ['png','pdf']:fig.savefig(p/('team-resources.'+ext),dpi=200,facecolor='white')
