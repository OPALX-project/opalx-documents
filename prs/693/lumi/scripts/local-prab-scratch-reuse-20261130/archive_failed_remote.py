from pathlib import Path
import json,subprocess,shutil
r=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/scratch-reuse-89288ced6-20261130');out=r/'failed-attempts/fixture-recursion';out.mkdir(parents=True,exist_ok=True)
a=subprocess.check_output(['sacct','-X','-j','24148252,24148253','-n','-P','--format=JobID,State,ExitCode,Elapsed'],universal_newlines=True);assert 'RUNNING'not in a and 'PENDING'not in a,a
(out/'slurm-accounting.txt').write_text(a)
for n in ['jobs.json','source-provenance.json','source-files.sha256','workflow.sha256','local-test-results.json','local-test-results.csv','opalx-source.tar.gz','lumi-bundle.tar.gz']:
 if(r/n).exists():shutil.copyfile(r/n,out/n)
for n in ['build-validation','logs']:
 if(r/n).exists()and not(out/n).exists():(r/n).rename(out/n)
(r/'logs').mkdir(exist_ok=True)
p=r/'src/unit_tests/AbsBeamline/TestScalingFFAMagnet.cpp';shutil.copyfile(p,out/'TestScalingFFAMagnet.cpp')
(out/'reason.json').write_text(json.dumps(dict(reason='Recursive test double in generic fallback coverage; production scratch code unchanged. Cancelled before profile start. Use analytic scalar fixture and rerun entire GPU matrix.',cancelled_build=24148252,cancelled_unstarted_profile=24148253),indent=2)+'\n')
print(json.dumps(dict(status='ARCHIVED',directory=str(out),accounting=a)))
