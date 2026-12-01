import fs from 'node:fs';import cp from 'node:child_process';
const src='/Users/adelmann/git/rings/match-test/injector2-870kev';let results=[];
for(const n of [1,2]){
 const dir=`runs/opalx-np${n}`;fs.mkdirSync(dir,{recursive:true});for(const name of ['lattice.in','orbit.in','setup.in','cof-match.in','cof-only.in'])fs.writeFileSync(`${dir}/${name}`,fs.readFileSync(`${src}/${name}`,'utf8').replace('../fieldmap/injector2-ZYKL9Z.NAR','/Users/adelmann/git/rings/match-test/fieldmap/injector2-ZYKL9Z.NAR'));
 for(const name of ['cof-only.in','cof-match.in']){const fd=fs.openSync(`${dir}/${name}.log`,'w');const r=cp.spawnSync('/opt/homebrew/bin/mpiexec',['-n',String(n),'--oversubscribe','--bind-to','none','/Users/adelmann/git/opalx-match/build_openmp/src/opalx','--input',name,'--info','4'],{cwd:dir,env:{...process.env,OMP_NUM_THREADS:'1',OMP_PROC_BIND:'false'},stdio:['ignore',fd,fd]});fs.closeSync(fd);results.push({ranks:n,input:name,exitCode:r.status});console.log(results.at(-1));}
}fs.writeFileSync('opalx-runs.json',JSON.stringify(results,null,2)+'\n');
