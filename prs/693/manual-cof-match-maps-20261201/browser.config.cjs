const {defineConfig}=require('/Users/adelmann/git/opalx-manual/node_modules/@playwright/test');
const fs=require('fs');
module.exports=defineConfig({
 testDir:'/Users/adelmann/git/opalx-manual/tests/browser',fullyParallel:false,workers:1,retries:0,
 outputDir:__dirname+'/playwright-artifacts',reporter:[['line'],['json',{outputFile:__dirname+'/version-selector-results.json'}]],
 use:{baseURL:JSON.parse(fs.readFileSync(__dirname+'/server.json')).url,browserName:'chromium',channel:'chrome',trace:'retain-on-failure'}
});
