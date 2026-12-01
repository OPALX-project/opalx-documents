import fs from 'node:fs';import cp from 'node:child_process';
const base='/Users/adelmann/git/opalx-match/build_openmp/unit_tests/AbsBeamline';
const flags=fs.readFileSync(`${base}/CMakeFiles/TestCyclotronSector.dir/flags.make`,'utf8');
const f=key=>flags.match(new RegExp(`^${key} = (.*)$`,'m'))[1].split(/\s+/);
const args=[...f('CXX_DEFINES'),...f('CXX_INCLUDES'),...f('CXX_FLAGS'),`${process.cwd()}/time-seed-search.cpp`];
const link=fs.readFileSync(`${base}/CMakeFiles/TestCyclotronSector.dir/link.txt`,'utf8').trim().split(/\s+/);
args.push('-L/opt/homebrew/opt/libomp/lib','-o',`${process.cwd()}/time-seed-search`,...link.slice(link.indexOf('TestCyclotronSector')+1));
const res=cp.spawnSync(link[0],args,{cwd:base,encoding:'utf8'});fs.writeFileSync('compile-new.log',res.stdout+res.stderr);console.log(res.status,(res.stdout+res.stderr).slice(-3000));
