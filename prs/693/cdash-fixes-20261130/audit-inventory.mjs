import fs from 'node:fs';
import path from 'node:path';
const root=path.dirname(new URL(import.meta.url).pathname);
const before=JSON.parse(fs.readFileSync(path.join(root,'release-inventory-before.json')));
const after=JSON.parse(fs.readFileSync(path.join(root,'release-inventory-after.json')));
const byName=new Map(after.tests.map(t=>[t.name,t]));
const property=(t,k)=>t.properties.find(p=>p.name===k)?.value;
const prefix=t=>t.command.slice(0,t.command.findIndex(s=>s.includes('/unit_tests/')));
for(const old of before.tests){
 const current=byName.get(old.name);if(!current)throw Error('Missing old target '+old.name);
 for(const key of ['TIMEOUT','PROCESSORS','LABELS','ENVIRONMENT','RUN_SERIAL'])
  if(JSON.stringify(property(old,key))!==JSON.stringify(property(current,key)))throw Error('Changed '+key+' '+old.name);
 if(JSON.stringify(prefix(old))!==JSON.stringify(prefix(current)))throw Error('Changed launcher '+old.name);
 if(!/^TestMatchCmd(MPI)?$/.test(old.name)&&JSON.stringify(old.command)!==JSON.stringify(current.command))throw Error('Changed command '+old.name);
}
const names=[...fs.readFileSync('/Users/adelmann/git/opalx-match/unit_tests/Track/TestMatchCmd.cpp','utf8').matchAll(/TEST_F\(MatchCommandTest,\s*(\w+)\)/g)].map(m=>'MatchCommandTest.'+m[1]);
const wildcard=(value,p)=>new RegExp('^'+p.replace(/[.+^${}()|[\]\\]/g,'\\$&').replaceAll('*','.*').replaceAll('?','.')+'$').test(value);
const selected=(name,filter)=>{const [positive,negative]=filter.split('-');return (positive||'*').split(':').some(p=>wildcard(name,p))&&!(negative||'').split(':').some(p=>p&&wildcard(name,p));};
const coverage=[];
for(const rank of [1,2]){
 const counts=Object.fromEntries(names.map(n=>[n,0]));
 for(const t of after.tests.filter(t=>t.name.startsWith('TestMatchCmd'))){
  const n=t.command.indexOf('-n');if(Number(t.command[n+1])!==rank)continue;
  const filter=t.command.find(s=>s.startsWith('--gtest_filter='))?.slice('--gtest_filter='.length)||'*';
  const matches=names.filter(n=>selected(n,filter));if(!matches.length)throw Error('Empty GTest selection '+t.name);
  for(const name of matches)counts[name]++;
  coverage.push({target:t.name,rank,timeout:property(t,'TIMEOUT'),matches});
 }
 for(const [name,count]of Object.entries(counts))if(count!==1)throw Error('Coverage '+rank+' '+name+': '+count);
}
const mpi=after.tests.filter(t=>{const n=t.command.indexOf('-n');return n>=0&&Number(t.command[n+1])===2;}).map(t=>t.name);
const result={before:before.tests.length,after:after.tests.length,mpiTargets:mpi.length,mpi,unchangedExistingTimeouts:true,unchangedExistingLaunchers:true,coverage};
fs.writeFileSync(path.join(root,'inventory-audit.json'),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result));
