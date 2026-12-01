"""Render the verified 70-emittance data with a fixed, readable legend."""
from pathlib import Path
import inspect,json,hashlib
import pandas as pd
import analyze_full_production as original
R=Path(__file__).resolve().parent;O=R/'analysis/results/footprints-reviewed';O.mkdir(parents=True,exist_ok=True)
source=inspect.getsource(original.figure)
assert 'axes[1].legend(frameon=False,fontsize=7.5)'in source
source=source.replace('def figure(', 'def figure_reviewed(').replace('axes[1].legend(frameon=False,fontsize=7.5)',"axes[1].legend(loc='upper left',frameon=True,facecolor='white',framealpha=.95,fontsize=7.5)")
namespace=dict(original.__dict__);namespace['OUT']=O;exec(compile(source,'reviewed_figure','exec'),namespace)
report=json.loads((R/'analysis/results/naff-comparison/comparison-summary.json').read_text());assert report['status']=='PASS'
original.plt.rcParams.update({'font.family':'DejaVu Serif','font.size':10,'pdf.fonttype':42,'savefig.dpi':300})
e=70;row=next(x for x in report['comparison']if x['emittance']==e)
new=R/('analysis/results/naff-comparison/emittance-%s/particle-tunes.csv.gz'%e)
old=R/('reference/previous-rf-naff/rf/emittance-%s/particle-tunes.csv.gz'%e)
namespace['figure_reviewed'](e,pd.read_csv(new),pd.read_csv(old),row['paper_delta_Qx']+3.233,pd.read_csv(R/'reference/zhou-fig6-digitized-hulls.csv'))
files=[p for p in O.iterdir()if p.is_file()and p.name!='SHA256SUMS']
(O/'SHA256SUMS').write_text(''.join('%s  %s\n'%(hashlib.sha256(p.read_bytes()).hexdigest(),p.name)for p in sorted(files)))
print('Legend-only redraw; all scientific data unchanged.',flush=True)
