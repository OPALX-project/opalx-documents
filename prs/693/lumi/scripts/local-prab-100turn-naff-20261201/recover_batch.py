from pathlib import Path
import json,subprocess,hashlib
W=Path('/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/turn100-gpu1-044cef873-20261130/analysis/naff100-20261201');q=json.loads((W/'jobs.json').read_text());assert q['analysis_job']=='24171585'
text=subprocess.check_output(['sacct','-X','-j','24171585','--noheader','--parsable2','--format=JobIDRaw,State,ExitCode'],universal_newlines=True);assert '24171585|FAILED|'in text,text
for n in ['analysis.sbatch','analysis-cpu.sbatch']:
 s=(W/n).read_text();old='NAFF_'+str(W)+'ERS';assert old in s
 (W/(n+'.24171585')).write_text(s);s=s.replace(old,'NAFF_WORKERS');(W/n).write_text(s)
assert 'export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NAFF_WORKERS=6'in(W/'analysis.sbatch').read_text()
subprocess.run(['bash','-n',str(W/'analysis.sbatch')],check=True)
(W/'workflow.sha256.24171585').write_bytes((W/'workflow.sha256').read_bytes())
names=[line.split('  ',1)[1]for line in(W/'workflow.sha256').read_text().splitlines()]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();(W/'workflow.sha256').write_text(''.join('%s  %s\n'%(sha(W/n),n)for n in names))
q['failed_initial_job']='24171585';q['initial_failure']='Batch placeholder corrupted NAFF_WORKERS export; failed before Python/data processing'
j=subprocess.check_output(['sbatch','--parsable',str(W/'analysis.sbatch')],universal_newlines=True).strip().split(';')[0];assert j.isdigit();q['analysis_job']=j;q['workflow_sha256']=sha(W/'workflow.sha256');(W/'jobs.json').write_text(json.dumps(q,indent=2)+'\n');print('JOBS='+json.dumps(q),flush=True)
