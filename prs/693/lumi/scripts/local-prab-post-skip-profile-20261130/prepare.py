from pathlib import Path
import hashlib,json
OUT=Path(__file__).resolve().parent
PRE=OUT.parent/'prab-field-skips-20261130'
REMOTE='/flash/project_465002453/2d5-PRAB-PAPER/analysis/benchmarks/field-skips-89288ced6-20261130'
TASK=REMOTE+'/post-skip-profile-20261130'
s=(PRE/'validate_run.py').read_text()
s=s.replace('ROOT=Path(__file__).resolve().parent\nBASE=ROOT.parent/\'hierarchy-opt-89288ced6-20261129\'', 'TASK=Path(__file__).resolve().parent\nROOT=TASK.parent\nBASE=ROOT')
s=s.replace("sys.path.insert(0,str(ROOT/'analysis'))", "sys.path[:0]=[str(ROOT/'analysis'),str(ROOT/'src/tools')]\nfrom analyse_external_fields import read_timing as read_stages\nimport subprocess")
s=s.replace('analysis/results/field-skips-50-%s','analysis/results/post-skip-profile-50-%s').replace('profiling=False','profiling=True')
s=s.replace("oldrun=BASE/'emittance-50/outputs/smok-24140990'", "oldrun=BASE/'emittance-50/outputs/smok-24146147'")
s=s.replace("BASE/'analysis/results/one-gpu-50-24140990/one-gpu-validation.json'", "BASE/'analysis/results/field-skips-50-24146147/skip-validation.json'")
s=s.replace("assert 'External-field profiling enabled:'not in(run/'run.log').read_text()", "assert 'External-field profiling enabled:'in(run/'run.log').read_text()\n    assert old['binary_sha256']==request['binary_sha256'] and old['source_fingerprint']==request['source_fingerprint']")
s=s.replace("assert not any(name.startswith('Ext ')for name in timing['timers']), 'Profiling timers registered'", """stages=read_stages(run/'timing.dat')
    for name in ['Ext field pass','Ext candidates','Ext FFA nonzero','Ext FFA fringe','Ext FFA alloc','Ext FFA release','Ext frame to local','Ext frame to bunch']:
        assert stages[name]['wall_max_s']>0,name
    for name in ['Ext FFA zero','Ext monitor pass']:assert stages[name]['wall_max_s']==0,name
    subprocess.run([sys.executable,str(ROOT/'src/tools/analyse_external_fields.py'),str(run/'timing.dat'),'--out',str(OUT/'ranking')],check=True)
    pd.DataFrame([dict(timer=k,**v,s_per_nominal_turn=v['wall_max_s']/timing['nominal_turns'])for k,v in stages.items()]).to_csv(OUT/'all-timers.csv',index=False)""")
s=s.replace('baseline_s_per_turn=a,skips_s_per_turn=b','clean_s_per_turn=a,profile_s_per_turn=b')
s=s.replace('baseline=a,skips=value','clean=a,profile=value').replace('skips_std_native_units','profile_std_native_units')
s=s.replace('reference_job=24140990','reference_job=24146147')
s=s.replace("'Unprofiled one-case comparison with same frozen inputs; single runs, not repeated-run uncertainty.'", "'Completed-device profiling adds fences. Compare stage costs here; use unprofiled job24146147 for performance.'")
s=s.replace("OUT/'skip-validation.json'","OUT/'profile-validation.json'")
s=s.replace('Unused frame round trips were removed; quantitative cross-build differences introduce no new numerical tolerance.', 'Same executable with profiling off/on; quantitative differences introduce no new numerical tolerance.')
(OUT/'validate_profile.py').write_text(s)
s=(PRE/'lumi/run.sbatch').read_text()
s=s.replace('--job-name=prab-fieldskips-50','--job-name=prab-postskip-profile-50').replace('--time=02:00:00','--time=00:45:00')
s=s.replace('--output='+REMOTE+'/logs/run-%j.log','--output='+TASK+'/logs/run-%j.log')
s=s.replace('root=$PWD','root=$PWD\nprofile_task="$root/post-skip-profile-20261130"\n(cd "$profile_task" && sha256sum --check workflow.sha256)')
s=s.replace('unset OPALX_PROFILE_EXTERNAL_FIELDS','export OPALX_PROFILE_EXTERNAL_FIELDS=1')
s=s.replace('python "$root/validate_run.py"', 'python "$profile_task/validate_profile.py"')
s=s.replace('date -u +%FT%TZ > COMPLETED', 'date -u +%FT%TZ > COMPLETED\nprintf \'OPALX_PROFILE_EXTERNAL_FIELDS=%s\\n\' "$OPALX_PROFILE_EXTERNAL_FIELDS" > profiling-environment.txt')
(OUT/'run.sbatch').write_text(s)
request=dict(goal='Profile current zero-field/monitor-skip executable before scratch-buffer reuse; no source or input change',root=REMOTE,task=TASK,reference_job=24146147,build_job=24146146,emittance=50,ranks=1,gpus=1,profiling=True,nominal_turns=1.2500481521083027,macroparticles=131072,max_steps=22854,binary_sha256='cab5ab1b2bba9ed6cf3cf51527e419290e2b5c6eff0d35ccb5fdb2e405b10d8e',source_fingerprint='3f9d2dfc266b0144a1ef3ba5ec2343367af534af4ae8d83fe9d5d847b3a93764')
(OUT/'request.json').write_text(json.dumps(request,indent=2)+'\n')
(OUT/'workflow.sha256').write_text(''.join(hashlib.sha256((OUT/n).read_bytes()).hexdigest()+'  '+n+'\n'for n in ['run.sbatch','validate_profile.py','request.json']))
(OUT/'HANDOFF.md').write_text('# Active: post-skip external-field profile\n\nGoal: same frozen tested current build and 50 emittance input,1GPU1rank,profile enabled,22854steps1.25T. No scratch reuse implemented. Reuse build24146146 binarycab5ab1b/source3f9d,cleanreference24146147. Prepared run.sbatch/validate_profile.py: identical inputs/immutableworkflow,35HIPgatesalreadyPASS,profilemarker+positivefringe/alloc/frame+zeroMONITORandzeroFFA timers,RFretentionlongitudinal gates,allfinalparticles/stats compared to samebinary cleanrun,no new tolerance. RemoteTASK '+TASK+'. Need submit once,watch to completed+validationPASS,collect verified evidence,plot remaining stagecosts,compare old pre-skip profile onlylike-peer,record limits andfinish. User authorizes run,not just submit. No source edits/newbuild/70/90production/commitpush. Task SSH /tmp/prab-post-skip-profile-%C.\n')
print(TASK)
