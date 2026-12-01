#!/usr/bin/env python3
"""Refit archived probe histories in a fresh workspace; never write into raw runs."""
from pathlib import Path
import argparse,datetime,subprocess,sys
HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--cases',type=Path,default=HERE/'cases')
p.add_argument('--out',type=Path,default=HERE/'results'/('refit-'+datetime.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')))
p.add_argument('--turn-windows',action='store_true',help='Also repeat4/6/8/late4 fits on fixed accepted core cohorts')
a=p.parse_args();a.out=a.out.resolve();a.cases=a.cases.resolve();a.out.mkdir(parents=True,exist_ok=False)
for e in [50,70,90]:
    src=(a.cases/f'emittance-{e}').resolve();dst=a.out/f'emittance-{e}';dst.mkdir()
    for name in ['runs','space-charge.json','space-charge-off.json']:(dst/name).symlink_to(src/name)
    with (dst/'analysis.log').open('w') as log:
        subprocess.run([sys.executable,str(HERE/'analyze_tunes.py'),str(dst),'--labels',str(HERE/f'emittance-{e}-source-labels.npz')],stdout=log,stderr=subprocess.STDOUT,check=True)
if a.turn_windows:
    # Original window estimator expects the50case at root and70/90 as children.
    view=a.out/'window-input';view.mkdir()
    for name in ['runs','space-charge-tunes.csv']:(view/name).symlink_to(a.out/'emittance-50'/name)
    for e in [70,90]:(view/f'emittance-{e}').symlink_to(a.out/f'emittance-{e}')
    subprocess.run([sys.executable,str(HERE/'analyze_turn_windows.py'),str(view),str(a.out/'turn-windows')],check=True)
print('New fits:',a.out)
